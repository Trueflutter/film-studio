"""EvoLink generation, preflight and recoverable local accounting."""
from __future__ import annotations

import hashlib
import re
import uuid
import math
from decimal import Decimal, ROUND_CEILING
from urllib.parse import urlsplit
import base64
import json
import mimetypes
import os
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

from .core import KIT_ROOT, PROJECT_ROOT, FilmError, Production, production_lock, die, to_float
from .log import add_take

PROVIDERS = {
    "evolink": {"key": "EVOLINK_API_KEY", "base": "https://api.evolink.ai/v1"},
}
MEDIA_EXT = (".mp4", ".mov", ".webm", ".png", ".jpg", ".jpeg", ".webp", ".wav", ".mp3")


def load_env() -> None:
    """Read KEY=value lines from the project's .env (never printed, never committed)."""
    for env in (PROJECT_ROOT / ".env", KIT_ROOT / ".env"):
        if not env.exists():
            continue
        for line in env.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                if k.strip() in ("EVOLINK_API_KEY", "EVOLINK_BASE_URL", "ELEVENLABS_API_KEY"):
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def _key(via: str) -> str:
    name = PROVIDERS[via]["key"]
    val = os.environ.get(name)
    if not val:
        die(f"{name} is not set. Add it to {PROJECT_ROOT / '.env'} (see .env.example).")
    return val


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        die("Unexpected redirect from generation provider")


def _http(method: str, url: str, headers: dict, body: dict | None = None, timeout: int = 90) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"User-Agent": "filmkit/1.3", **headers, "Content-Type": "application/json"})
    try:
        with urllib.request.build_opener(NoRedirect).open(req, timeout=timeout) as r:
            raw = r.read().decode() or "{}"
    except urllib.error.HTTPError as e:
        die(f"{method} {url.split('?')[0]} → HTTP {e.code}")
    except urllib.error.URLError as e:
        raise ConnectionError(str(e))
    try:
        result = json.loads(raw)
        if not isinstance(result, dict):
            die("Malformed provider response")
        return result
    except ValueError:  # a gateway page instead of JSON: treat it like a dropped connection
        raise ConnectionError(f"non-JSON reply from {url.split('?')[0]}")


def _value(v: str):
    """--param values: numbers, true/false, JSON objects/arrays, else strings."""
    try:
        return json.loads(v)
    except ValueError:
        return v


HOSTED_TTL_S = 23 * 3600  # EvoLink output links last about 24 hours
UPLOAD_URL = "https://files-api.evolink.ai/api/v1/files/upload/base64"  # files kept 72 hours


def _upload(prod: Production, p: Path) -> str:
    """Upload a local file to EvoLink's file store once; reuse the link until it nearly expires."""
    # Store expiring upload URLs outside the project and never include them in the ledger.
    folder = Path.home() / ".cache" / "filmkit" / hashlib.sha256(str(prod.root.resolve()).encode()).hexdigest()
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    cache_f = folder / "uploads.json"
    cache = json.loads(cache_f.read_text()) if cache_f.exists() else {}
    # Different boards reuse panel filenames. A provider may serve the old file
    # for a repeated name. Key both the cache and remote name by the same bytes.
    # SHA-256 also invalidates older cached links created with plain filenames.
    content = p.read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    remote_name = f"ref-{digest[:32]}{p.suffix.lower()}"
    hit = cache.get(digest)
    if hit and hit["until"] - time.time() > 3600:
        return hit["url"]
    mime = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
    data = f"data:{mime};base64,{base64.b64encode(content).decode()}"
    print(f"  uploading {p.name} to EvoLink (kept 72 hours)")
    r = _http("POST", UPLOAD_URL, {"Authorization": f"Bearer {_key('evolink')}"},
              {"base64_data": data, "file_name": remote_name}, timeout=300)
    d = r.get("data") or {}
    link = d.get("file_url")
    if not link:
        die("EvoLink upload failed")
    cache[digest] = {"url": link, "until": time.time() + 71 * 3600, "file": p.name}
    _atomic_json(cache_f, cache)
    return link


def _input_path(prod, path):
    source = Path(os.path.abspath(path))
    target = path.resolve()
    if source.is_relative_to(prod.root.absolute()) and not target.is_relative_to(prod.root.resolve()):
        die("Input link outside production")
    return target


def _reference(prod, src, kind):
    """Return a URL or a validated local Path. Never upload during preflight."""
    if src.startswith(("https://", "http://")):
        try:
            if urlsplit(src).hostname and not any(c.isspace() for c in src):
                return src
        except ValueError:
            pass
        die("Invalid reference URL")
    p = Path(src).expanduser()
    row = next((t for t in prod.takes() if t["take"].upper() == src.upper()), None)
    if row:
        p = (prod.root / row["file"]).resolve()
        if not p.is_relative_to(prod.root.resolve()):
            die("Take file outside production")
    p = _input_path(prod, p)
    types = {"image": (".png", ".jpg", ".jpeg", ".webp"), "audio": (".wav", ".mp3", ".m4a", ".aac"),
             "video": (".mp4", ".mov", ".webm")}
    if not p.is_file() or p.suffix.lower() not in types[kind] or not os.access(p, os.R_OK):
        die(f"Expected a readable {kind} file")
    if row:
        link, made = row.get("source_url", ""), to_float(row.get("source_at"))
        if link.startswith("https://") and 0 <= time.time() - made < HOSTED_TTL_S:
            return link
    return p


def _materialize(prod, body, preview):
    def convert(ref):
        if isinstance(ref, Path):
            return f"<uploaded at run time: {ref.name}>" if preview else _upload(prod, ref)
        return "[private reference]" if preview else ref

    for key in ("image_start", "image_end", "image_urls", "video_urls", "audio_urls"):
        if key in body:
            value = body[key]
            body[key] = [convert(v) for v in value] if isinstance(value, list) else convert(value)


def _result_url(result):
    results = result.get("results")
    if isinstance(results, list) and results:
        url = results[0]
        if isinstance(url, dict):
            url = url.get("url")
        if isinstance(url, str) and url.startswith("https://") and urlsplit(url).hostname:
            return url
    die("Missing HTTPS media URL. Keep this job for recovery.")


def _download(url: str, dest: Path, tries: int = 3) -> None:
    for n in range(1, tries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "filmkit"})
            with urllib.request.urlopen(req, timeout=120) as r, dest.open("wb") as f:
                while True:
                    chunk = r.read(1 << 18)
                    if not chunk:
                        break
                    f.write(chunk)
            return
        except (TimeoutError, urllib.error.URLError, ConnectionError) as e:
            if n == tries:
                die(f"download failed after {tries} tries ({e}). The job is done and still pending: "
                    "run `film jobs --resume` to collect it without paying again.")
            print(f"  download hiccup ({e}); retrying")
            time.sleep(3 * n)


def _poll(fetch, done, failed, label: str, max_wait: int = 900, every: int = 5) -> dict:
    t0, last = time.time(), ""
    while True:
        try:
            d = fetch()
        except ConnectionError as e:  # the job keeps running server-side; keep asking
            print(f"  poll hiccup ({e}); retrying")
            d = {}
        if not isinstance(d, dict):
            die("Malformed task response")
        st = str(d.get("status", "")).lower()
        if st and st != last:
            print(f"  {label}: {st}")
            last = st
        if st in done:
            return d
        if st in failed:
            die(f"generation failed ({st})")
        if time.time() - t0 > max_wait:
            die(f"still '{st}' after {max_wait}s. It is still recorded as pending: run `film jobs --resume` later.")
        time.sleep(every)


ROUTES = ("text-to-video", "image-to-video", "reference-to-video")
OMNI = "gemini-omni-1.2-flash-"
OMNI_OPERATIONS = ("video-extend", "video-edit", "video-upscale")
RATE_ALIASES = {
    ("ark", "dreamina-seedance-2-5-260628"): "seedance-2-5",
    **{("evolink", family + "-" + route): family
       for family in ("seedance-2.5", "kling-v4") for route in ROUTES},
    **{("evolink", OMNI + route): "gemini-omni-1.2" for route in ROUTES + OMNI_OPERATIONS},
}


def rate_for(via: str, model: str, res: str) -> float | None:
    rates_file = Path(__file__).with_name("rates.json")
    if not rates_file.exists():
        return None
    rates = json.loads(rates_file.read_text()).get("per_second", {})
    model = RATE_ALIASES.get((via, model), model)
    return rates.get(f"{via}:{model}:{res}", rates.get(f"{via}:{model}"))


def _validate_video(model, images, videos, sounds, duration, res, audio, seed):
    omni = model.startswith("gemini-omni-")
    kling = model.startswith("kling-v4")
    seedance = model.startswith("seedance-")
    if not (omni or kling or seedance):
        return
    route = next((r for r in ROUTES + OMNI_OPERATIONS if model.endswith("-" + r)), "")
    family = model.removesuffix("-" + route)
    if family not in ("gemini-omni-1.2-flash", "kling-v4", "seedance-2.5", "seedance-2.0",
                      "seedance-2.0-fast") or route not in (ROUTES + OMNI_OPERATIONS if omni else ROUTES):
        die("Unsupported model route")
    allowed = ("720p", "1080p") if kling else ("480p", "720p", "1080p")
    if omni:
        allowed = ("1080p", "4k") if route == "video-upscale" else ("360p", "720p", "1080p", "4k")
    elif family.startswith("seedance-2.0"):
        allowed = ("480p", "720p")
    if res and res not in allowed:
        die("Unsupported resolution")
    if (omni and (sounds or audio is False)) or (kling and (sounds or audio)) or (seedance and seed):
        die("Unsupported audio or seed option")
    if route == "text-to-video" and (images or videos or sounds):
        die("Text route takes no references")
    if route == "image-to-video" and (not 1 <= len(images) <= 2 or videos or sounds):
        die("Use one or two images for the image route")
    if route == "reference-to-video" and (not (images or videos) or
            (omni and (len(images) > 10 or len(videos) > 3))):
        die("Invalid visual references")
    if route in OMNI_OPERATIONS and (len(videos) != 1 or images):
        die("Supply exactly one input video")
    if route in ("video-edit", "video-upscale"):
        if duration is not None:
            die("This route keeps the input duration")
        return
    lo, hi = (4, 30) if seedance else (3, 30)
    if family.startswith("seedance-2.0"):
        hi = 15
    if omni:
        hi = 10 if route == "video-extend" or (route == "image-to-video" and len(images) == 2) else 15
    if (omni and duration is None) or (duration is not None and not lo <= duration <= hi):
        die(f"Duration must be {lo} to {hi} seconds")


def default_image_model(via: str) -> str:
    """The still-image model `film gen --image-gen` uses when --model is left out: rates.json
    "default_image_model" (GPT Image 2.6 where the provider carries it)."""
    rates_file = Path(__file__).with_name("rates.json")
    return json.loads(rates_file.read_text()).get("default_image_model", {}).get(via, "") if rates_file.exists() else ""


def credit_usd(tool: str) -> float | None:
    """USD per credit for a credit platform (rates.json "per_credit"), e.g. aristotto."""
    rates = json.loads((KIT_ROOT / "filmkit" / "rates.json").read_text())
    v = rates.get("per_credit", {}).get((tool or "").lower())
    return float(v) if v is not None else None


def build_payload(via: str, model: str, prompt: str, images: list[str], image_role: str,
                  duration: int | None, res: str, aspect: str, audio: bool | None,
                  seed: str, draft: bool, draft_task: str | None, params: dict,
                  kind: str = "video", audio_refs: list[str] | None = None,
                  audio_role: str = "", video_refs: list[str] | None = None) -> tuple[str, dict]:
    """Return (url, body) for the provider's create call."""
    if via != "evolink" or os.environ.get("EVOLINK_BASE_URL"):
        die("Use the official EvoLink gateway")
    if not re.fullmatch(r"[a-zA-Z0-9_.-]+", model):
        die("Specify a valid model ID")
    if draft or draft_task or audio_role:
        die("No linked promotion or custom audio roles here. Use an explicit resolution.")
    base = PROVIDERS["evolink"]["base"]
    allowed = {"quality", "size", "resolution"} if kind == "image" else set()
    if params.keys() - allowed or any(not isinstance(v, str) for v in params.values()):
        die("Unsupported parameter or attempt to override a priced field")
    body = {"model": model, "prompt": prompt}
    if model == OMNI + "video-upscale":
        body.pop("prompt")
    if images:
        body["image_urls"] = images
    if audio_refs:
        body["audio_urls"] = audio_refs
    if video_refs:
        body["video_urls"] = video_refs
    if kind == "image":
        if model.startswith(("happywan-", "gemini-omni-", "kling-v4", "seedance-")):
            die("Video model on image endpoint")
        if audio_refs or video_refs or image_role or duration is not None or audio is not None or seed or res:
            die("Unexpected video options for a still")
        return f"{base}/images/generations", {**body, "n": 1, **params}
    if kind != "video" or model.startswith(("gpt-image-", "nano-banana", "gemini-nano-banana", "gemini-3-pro-image")):
        die("Wrong generation endpoint")
    if seed and not seed.isdecimal():
        die("Use a numeric seed")
    _validate_video(model, images, video_refs or [], audio_refs or [], duration, res, audio, seed)
    if duration is not None and duration <= 0:
        die("Duration must be positive")
    if image_role and model != "happywan-1.0-image-to-video":
        die("This route cannot assign an image role")
    if model.startswith("happywan-"):
        if res not in ("480p","720p","1080p") or not duration or not 2 <= duration <= 45:
            die("HappyWan needs 2 to 45 seconds at 480p, 720p or 1080p")
        if seed or aspect not in ("adaptive","16:9","9:16","4:3","3:4","1:1","21:9"):
            die("Unsupported HappyWan seed or aspect")
        if model == "happywan-1.0-image-to-video":
            if not 1 <= len(images) <= 2 or audio_refs or video_refs or image_role not in ("","first_frame","last_frame"):
                die("Use a start and/or end image only")
            if image_role == "last_frame" and len(images) != 1:
                die("A last frame alone takes one image")
            body.pop("image_urls")
            body["image_end" if image_role == "last_frame" else "image_start"] = images[0]
            if len(images) == 2:
                body["image_end"] = images[1]
        elif model == "happywan-1.0-reference-video":
            if not (images or video_refs) or len(images)>50 or len(audio_refs or [])>10 or len(video_refs or [])>10:
                die("Use 1 or more visual references, at most 50 images, 10 audio and 10 video files")
        elif model != "happywan-1.0-text-to-video" or images or audio_refs or video_refs:
            die("Unsupported HappyWan route or reference combination")
    if model.startswith(OMNI):
        # Gemini Omni: `resolution` (not `quality`), sound always on (no audio field), and
        # edit / extend / upscale follow the input video's shape and length.
        follows_input = any(m in model for m in ("video-edit", "video-extend", "video-upscale"))
        opt = {"duration": None if ("video-edit" in model or "video-upscale" in model) else duration,
               "resolution": res, "aspect_ratio": "auto" if follows_input else aspect,
               "seed": int(seed) if seed else None}
        body.update({k: v for k, v in opt.items() if v not in (None, "")})
        return f"{base}/videos/generations", {**body, **params}
    # image-to-video takes its shape from the start frame (EvoLink rejects anything but "adaptive");
    # Kling 4 rejects any sound field (HTTP 400)
    opt = {"duration": duration, "quality": res,
           "aspect_ratio": "adaptive" if "image-to-video" in model else aspect,
           "generate_audio": None if "kling-v4" in model else audio,
           "seed": int(seed) if seed else None}
    body.update({k: v for k, v in opt.items() if v not in (None, "")})
    return f"{base}/videos/generations", {**body, **params}


def generate(prod: Production, shot: str, via: str, model: str, prompt_file: str | None,
             images: list[str], image_role: str = "", duration: int | None = None, res: str = "",
             aspect: str = "", audio: bool | None = None, seed: str = "", count: int = 1,
             stage: str = "", draft: bool = False, from_draft: str | None = None,
             cost: str = "", params: list[str] | None = None, mode: str = "",
             kind: str = "video", dry_run: bool = False, audio_refs: list[str] | None = None,
             audio_role: str = "", video_refs: list[str] | None = None) -> list[dict]:
    load_env()
    if via not in PROVIDERS:
        die(f"--via must be one of {', '.join(PROVIDERS)}")
    extra = {}
    for p in params or []:
        if "=" not in p:
            die(f"--param expects key=value, got {p}")
        k, v = p.split("=", 1)
        extra[k] = _value(v)
    if kind == "image" and not model:
        model = default_image_model(via)
        if model:
            print(f"no --model: using {model} (default still-image model for {via}; see rates.json)")
        else:
            die(f"no default still-image model for {via}: pass --model")
    prompt = ""
    if prompt_file:
        pf = _input_path(prod, Path(prompt_file).expanduser())
        if not pf.is_file() or pf.suffix.lower() not in (".md", ".txt", ".json") or pf.name.startswith(".env"):
            die(f"prompt file not found: {prompt_file}")
        prompt = pf.read_text(encoding="utf-8").strip()
    upscale = model == OMNI + "video-upscale"
    if (not prompt and not upscale) or not re.fullmatch(r"[A-Za-z0-9_-]+", shot) or count < 1 or from_draft:
        die("Supply a shot ID, a prompt and a positive count. Linked promotion is unsupported.")
    refs = images + (audio_refs or []) + (video_refs or [])
    def resolve(items, role):
        return [_reference(prod, item, role) for item in items or []]

    url, body = build_payload(via, model, prompt, resolve(images, "image"), image_role, duration, res,
                              aspect or prod.cfg["aspect"], audio, seed, draft, None, extra, kind,
                              resolve(audio_refs, "audio"), audio_role, resolve(video_refs, "video"))
    rate = rate_for(via, model, res) if kind == "video" and res and not video_refs else None
    estimate = float((Decimal(str(rate or 0)) * (duration or 0)).quantize(Decimal(".01"), rounding=ROUND_CEILING))
    amount = to_float(cost) if cost else estimate
    if cost and (not math.isfinite(amount) or amount <= 0 or amount < estimate or amount > 1e20):
        die("Invalid per-take reservation or below estimated cost")
    if amount:
        amount = float(Decimal(str(amount)).quantize(Decimal(".01"), rounding=ROUND_CEILING))
        print(f"Reserve USD {count * amount:.2f} for {count} take(s), estimated.")
    else:
        print("Cost unknown. Specify a director-approved --cost in USD per take.")
    if dry_run:
        _materialize(prod, body, preview=True)
        print(f"POST {url}\n{json.dumps(body, indent=2, ensure_ascii=False)}")
        return []
    if not amount:
        die("Missing cost reservation")
    headers = {"Authorization": f"Bearer {_key(via)}"}
    rows = []
    with production_lock(prod):
        budget = to_float(prod.cfg.get("budget_usd"))
        if not math.isfinite(budget) or budget <= 0 or round(committed(prod) + count * amount, 8) > budget:
            die("Batch exceeds the available production budget including pending jobs")
        # Preflight already validated every reference, role and priced field.
        _materialize(prod, body, preview=False)
        for _ in range(count):
            rec = dict(job="unconfirmed-"+uuid.uuid4().hex, shot=shot, via=via, model=model,
                       stage=stage or "draft", res=res, mode=mode, prompt=prod.rel(Path(prompt_file)) if prompt_file else "",
                       refs=" ".join("[remote]" if "://" in x else x for x in refs),
                       seed=seed, cost=amount, duration=duration, notes="estimated USD")
            pending = _pending(prod)
            pending.append(rec)
            _save_pending(prod, pending)
            created = _http("POST", url, headers, body)
            rec["job"] = _task_id(created.get("id"))
            _save_pending(prod, pending)
            result = created if created.get("results") else _wait(rec, headers)
            rows.append(_finish(prod, rec, result))
    return rows


def _atomic_json(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", delete=False) as f:
        json.dump(data, f)
        f.flush()
        os.fsync(f.fileno())
    Path(f.name).replace(path)


def _pending(prod):
    path = prod.dir("shots") / ".pending_jobs.json"
    return json.loads(path.read_text()) if path.exists() else []


def _save_pending(prod, jobs):
    _atomic_json(prod.dir("shots") / ".pending_jobs.json", jobs)


def committed(prod):
    rows = prod.takes()
    logged = {r.get("job") for r in rows}
    total = sum(max(0., to_float(r["cost_usd"])) for r in rows)
    for rec in _pending(prod):
        if rec["job"] in logged:
            continue
        reserved = to_float(rec.get("cost")) or to_float(rec.get("rate")) * to_float(rec.get("duration"))
        if not math.isfinite(reserved) or reserved <= 0:
            die("Reconcile unpriced pending jobs before spending")
        total += reserved
    return total


def _task_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,200}", value):
        die("Invalid task ID. Reconcile the pending job before continuing.")
    return value


def _wait(rec, headers):
    job = _task_id(rec["job"])
    if rec["via"] != "evolink" or job.startswith("unconfirmed-") or os.environ.get("EVOLINK_BASE_URL"):
        die("Reconcile this job manually. No automatic resubmission.")
    url = PROVIDERS["evolink"]["base"] + "/tasks/" + job
    return _poll(lambda: _http("GET", url, headers),
                 {"completed", "succeeded", "success"}, {"failed", "error", "cancelled"}, job[:14])


def _finish(prod, rec, result):
    row = next((r for r in prod.takes() if r.get("job") == rec["job"]), None)
    if not row:
        media = _result_url(result)
        ext = Path(urlsplit(media).path).suffix.lower()
        with tempfile.TemporaryDirectory() as tmp:
            local = Path(tmp) / ("out" + (ext if ext in MEDIA_EXT else ".mp4"))
            _download(media, local)
            duration = rec.get("duration") or result.get("duration") or 0
            spent = rec.get("cost") or to_float(rec.get("rate")) * to_float(duration)
            row = add_take(prod, rec["shot"], str(local), stage=rec["stage"], tool=rec["via"],
                           model=rec["model"], mode=rec["mode"], res=rec["res"], cost=spent,
                           prompt=rec["prompt"], refs=rec["refs"], seed=str(result.get("seed", rec.get("seed", ""))),
                           move=True, notes=rec["notes"], job=rec["job"])
    _save_pending(prod, [j for j in _pending(prod) if j["job"] != rec["job"]])
    print(f"Logged {row['take']} in {row['file']}")
    return row


def jobs(prod: Production, resume: bool = False) -> None:
    load_env()
    with production_lock(prod):
        pending = _pending(prod)
        if not pending:
            print("no pending jobs")
        unresolved = 0
        for rec in pending:
            print(f"{rec['job']}  {rec['shot']}  {rec['via']} {rec['model']}")
            if not resume:
                continue
            if rec["via"] != "evolink" or rec["job"].startswith("unconfirmed-"):
                print("Requires manual reconciliation. No resubmission.")
                continue
            try:
                done = any(r.get("job") == rec["job"] for r in prod.takes())
                result = {} if done else _wait(rec, {"Authorization": f"Bearer {_key('evolink')}"})
                _finish(prod, rec, result)
            except (FilmError, OSError, ValueError, KeyError) as exc:
                unresolved += 1
                print("Kept pending for reconciliation.", exc if isinstance(exc, FilmError) else type(exc).__name__)
        if unresolved:
            die(f"{unresolved} job(s) still pending. Reconcile before retrying.")
