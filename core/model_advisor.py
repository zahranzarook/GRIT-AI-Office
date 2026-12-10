"""Which local model should this computer run? Uses a system scan (core/system_scan.py) and the catalogue
(core/model_catalog.json) and is honest about memory: model weights + working memory for the context + one extra
context per agent running at the same time.

All numbers are estimates for 4-bit models in Ollama; they are shown to the owner as "about", never as promises.
"""
import json
import os

CATALOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model_catalog.json")
AGENT_RANK = {"poor": 0, "basic": 1, "good": 2, "strong": 3}
OVERHEAD_GB = 0.6          # Ollama runtime + buffers
DEFAULT_CONTEXT = 8192     # tokens the office asks for per request (llm.py num_ctx)


def catalog():
    with open(CATALOG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)["models"]


def kv_gb_per_8k(params_b, active_b=None):
    """Working memory (KV cache) for 8K tokens of context, by model size. Conservative."""
    p = params_b
    if p <= 1:
        return 0.1
    if p <= 4:
        return 0.35
    if p <= 9:
        return 0.6
    if p <= 14:
        return 1.0
    return 1.6


def need_gb(model, context=DEFAULT_CONTEXT, parallel=1):
    """About how much memory the model needs with `parallel` agents each using `context` tokens."""
    kv = kv_gb_per_8k(model["params_b"], model.get("active_b")) * (context / 8192.0) * max(1, parallel)
    return round(model["download_gb"] + OVERHEAD_GB + kv, 1)


def budget(scan):
    """Memory the model may use without slowing the computer to a crawl, and where it runs.

    Returns {"gb", "where", "speed", "note"}; gb is None when memory couldn't be read."""
    ram = (scan.get("memory") or {}).get("total_gb")
    accel = scan.get("acceleration") or "cpu"
    gpus = scan.get("gpus") or []
    if accel == "metal" and ram:
        # macOS lets the GPU use about three quarters of memory; keep some room for the OS and apps
        return {"gb": round(ram * 0.75 - 0.8, 1), "where": "Apple GPU (shared memory)", "speed": "fast", "note": ""}
    if accel in ("cuda", "rocm"):
        vram = max([g.get("vram_gb") or 0 for g in gpus if not g.get("unified")] or [0])
        if vram:
            return {"gb": round(vram * 0.92 - 0.3, 1), "where": "graphics card (%s GB)" % vram, "speed": "fast",
                    "ram_gb": round(ram * 0.5, 1) if ram else 0, "note": ""}
    if ram:
        return {"gb": round(ram * 0.75 - 1.0, 1), "where": "processor only (no supported graphics card)", "speed": "slow",
                "note": "Without a supported graphics card, replies take noticeably longer. Smaller models feel much faster."}
    return {"gb": None, "where": "unknown", "speed": "unknown", "note": "Couldn't read this computer's memory."}


def _fit(model, b, context, parallel):
    """'comfortable', 'tight', 'split' (part on graphics card, part in memory: slower) or 'no'."""
    need = need_gb(model, context, parallel)
    if b["gb"] is None:
        return "unknown"
    if need <= b["gb"] * 0.85:
        return "comfortable"
    if need <= b["gb"]:
        return "tight"
    if b.get("ram_gb") and need <= b["gb"] + b["ram_gb"]:
        return "split"
    return "no"


def _card(model, b, context, parallel, installed, free_disk):
    fit = _fit(model, b, context, parallel)
    speed = b["speed"]
    if fit == "split":
        speed = "slow"
    if model.get("active_b") and speed == "slow":
        speed = "ok"  # mixture-of-experts: only a few billion parameters work per word
    disk_ok = free_disk is None or model["tag"] in installed or free_disk >= model["download_gb"] + 2
    return {
        "tag": model["tag"], "family": model["family"], "params_b": model["params_b"], "download_gb": model["download_gb"],
        "need_gb": need_gb(model, context, parallel), "fit": fit, "speed": speed, "agent": model["agent"],
        "tools": model["tools"], "vision": model.get("vision", False), "context_k": model["context_k"],
        "strengths": model["strengths"], "limits": model["limits"], "licence": model["licence"],
        "installed": model["tag"] in installed, "disk_ok": disk_ok,
        "for_agents": model["tools"] and AGENT_RANK[model["agent"]] >= AGENT_RANK["good"],
    }


def recommend(scan, context=DEFAULT_CONTEXT, parallel=1):
    """{"budget", "recommended", "lighter", "stronger", "installed", "all", "warnings"} for the setup wizard."""
    b = budget(scan)
    oll = scan.get("ollama") or {}
    installed = {m["name"] for m in oll.get("models", []) if m.get("name")}
    free_disk = ((scan.get("disk") or {}).get("models") or {}).get("free_gb")
    cards = [_card(m, b, context, parallel, installed, free_disk) for m in catalog()]
    usable = [c for c in cards if c["fit"] in ("comfortable", "tight") and c["disk_ok"]]
    agents = [c for c in usable if c["for_agents"]]
    by_size = lambda c: (c["params_b"], c["download_gb"])
    if b["speed"] == "slow":  # processor only: a mid-size model answers several times faster, so prefer up to ~4B
        quick = [c for c in agents if c["params_b"] <= 4.5]
        agents = quick or agents
    comfortable = sorted([c for c in agents if c["fit"] == "comfortable"], key=by_size)
    rec = comfortable[-1] if comfortable else (sorted(agents, key=by_size)[-1] if agents else None)
    if rec is None:  # nothing agent-grade fits: best small tool model, clearly flagged
        small = sorted([c for c in usable if c["tools"]], key=by_size)
        rec = small[-1] if small else None
    lighter = None
    stronger = None
    if rec:
        smaller = sorted([c for c in usable if c["tools"] and by_size(c) < by_size(rec)], key=by_size)
        lighter = smaller[-1] if smaller else None
        bigger = sorted([c for c in cards if c["tools"] and by_size(c) > by_size(rec) and c["fit"] in ("comfortable", "tight", "split")
                         and c["disk_ok"]], key=by_size)
        stronger = bigger[0] if bigger else None
    warnings = []
    if b["note"]:
        warnings.append(b["note"])
    if rec and not rec["for_agents"]:
        warnings.append("This computer only fits a small model. Simple writing works; research, planning and hand-offs "
                        "between agents will be unreliable. Adding a free Gemini or Groq key in Integrations helps.")
    if rec is None:
        warnings.append("No local model fits comfortably on this computer. Use an online AI provider in Integrations, "
                        "or free up memory and disk space.")
    if free_disk is not None and free_disk < 5:
        warnings.append("Only %.1f GB free on the disk where models are stored." % free_disk)
    if parallel > 1:
        warnings.append("Running %d agents at the same time needs extra memory for each one (included above)." % parallel)
    if not oll.get("installed"):
        warnings.append("Ollama isn't installed yet. It's free: ollama.com/download")
    elif not oll.get("running"):
        warnings.append("Ollama is installed but not running. Open the Ollama app.")
    installed_cards = []
    by_tag = {c["tag"]: c for c in cards}
    for m in oll.get("models", []):
        c = by_tag.get(m["name"])
        if c:
            installed_cards.append(c)
        else:  # a model we don't know: judge by its size only
            size = m.get("size_gb") or 0
            fit = "unknown" if b["gb"] is None else ("comfortable" if size + OVERHEAD_GB + 0.6 <= b["gb"] * 0.85 else
                                                      "tight" if size + OVERHEAD_GB + 0.6 <= b["gb"] else "no")
            installed_cards.append({"tag": m["name"], "family": m.get("family") or "", "download_gb": size, "fit": fit,
                                    "installed": True, "agent": "unknown", "tools": None, "for_agents": None,
                                    "strengths": "", "limits": "Not in the office's catalogue: test it before giving it to agents.",
                                    "licence": "See the model's page", "parameters": m.get("parameters"),
                                    "quantization": m.get("quantization")})
    return {"budget": b, "context": context, "parallel": parallel, "recommended": rec, "lighter": lighter,
            "stronger": stronger, "installed": installed_cards, "all": cards, "warnings": warnings}


def check_for_agent(tag, scan, needs_tools=True, context=DEFAULT_CONTEXT, parallel=1):
    """A short warning if `tag` is a poor choice for an agent on this computer ('' when it's fine)."""
    r = recommend(scan, context, parallel)
    card = next((c for c in r["all"] + r["installed"] if c["tag"] == tag), None)
    if not card:
        return ""
    if card["fit"] == "no":
        return "%s needs about %s GB; this computer has about %s GB for models." % (tag, card.get("need_gb"), r["budget"]["gb"])
    if needs_tools and card.get("tools") is False:
        return "%s doesn't support tool calling, so this agent can't use its tools with it." % tag
    if card.get("agent") in ("poor", "basic"):
        return "%s is small: fine for simple writing, unreliable for multi-step agent work." % tag
    return ""
