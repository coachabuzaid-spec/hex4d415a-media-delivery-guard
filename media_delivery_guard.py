"""Portable metadata-only delivery guard adapted from the local media handoff."""
import hashlib
import pathlib
import re

CATEGORIES=frozenset(("image","video","rejected"))
EXTENSIONS=frozenset((".png",".jpg",".mp4"))
RESERVED=frozenset(("CON","PRN","AUX","NUL",*(f"COM{i}" for i in range(1,10)),*(f"LPT{i}" for i in range(1,10))))

def validate_name(name):
    if not isinstance(name,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 ._-]{1,150}",name) or name.endswith(("."," ")):
        raise ValueError("invalid delivery filename")
    if name.split(".",1)[0].rstrip().upper() in RESERVED:
        raise ValueError("reserved device filename")
    if pathlib.PurePath(name).suffix.lower() not in EXTENSIONS:
        raise ValueError("unsupported extension")
    return name

def validate_delivery(source_name,category,name):
    validate_name(source_name)
    validate_name(name)
    if not isinstance(category,str) or category not in CATEGORIES:
        raise ValueError("invalid category")
    source_suffix=pathlib.PurePath(source_name).suffix.lower()
    if pathlib.PurePath(name).suffix.lower()!=source_suffix:
        raise ValueError("extension mismatch")
    if (category=="image" and source_suffix==".mp4") or (category=="video" and source_suffix!=".mp4"):
        raise ValueError("wrong category")
    return name

def sha256_bytes(data):
    if not isinstance(data,bytes):
        raise ValueError("expected bytes")
    return hashlib.sha256(data).hexdigest()

def valid_digest(value):
    return isinstance(value,str) and re.fullmatch(r"[0-9a-f]{64}",value) is not None

def delivery_plan(source_name,category,name,digest,inventory):
    """Return a deterministic plan, never write or publish a file."""
    validate_delivery(source_name,category,name)
    if not valid_digest(digest) or not isinstance(inventory,dict) or len(inventory)>10000:
        raise ValueError("invalid digest or inventory")
    # Windows-compatible case-insensitive collision handling.
    known={}
    for key,value in inventory.items():
        validate_name(key)
        if not valid_digest(value) or key.casefold() in known:
            raise ValueError("invalid or ambiguous inventory")
        known[key.casefold()]=(key,value)
    existing=known.get(name.casefold())
    if existing is None:
        return {"name":name,"state":"new"}
    if existing[1]==digest:
        return {"name":existing[0],"state":"reuse"}
    p=pathlib.PurePath(name)
    # Retain the original collision suffix convention, but fail closed on a second collision.
    tail=" - "+digest[:8]+p.suffix
    candidate=p.stem[:151-len(tail)].rstrip(" .")+tail
    validate_delivery(source_name,category,candidate)
    existing=known.get(candidate.casefold())
    if existing is None:
        return {"name":candidate,"state":"new"}
    if existing[1]==digest:
        return {"name":existing[0],"state":"reuse"}
    return {"name":candidate,"state":"conflict"}

def verify_copy(expected,actual):
    return valid_digest(expected) and valid_digest(actual) and expected==actual

def plan_batch(requests,inventory):
    """Reserve proposed names in memory so same-batch collisions are visible."""
    if not isinstance(requests,list) or not 1<=len(requests)<=100:raise ValueError("invalid requests")
    if not isinstance(inventory,dict) or len(inventory)>9900:raise ValueError("invalid inventory")
    known=dict(inventory);results=[]
    for r in requests:
        if not isinstance(r,dict) or set(r)!={"source_name","category","name","digest"}:raise ValueError("invalid request")
        p=delivery_plan(r["source_name"],r["category"],r["name"],r["digest"],known)
        if p["state"]=="new":known[p["name"]]=r["digest"]
        results.append(p)
    return {"plans":results,"conflicts":sum(p["state"]=="conflict" for p in results),"writes":0}
