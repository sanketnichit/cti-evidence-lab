"""Replay bounded occurrence-preservation controls with optional offline JSON Schemas."""
import argparse
from collections import defaultdict
from datetime import datetime, timedelta, timezone
import hashlib
from itertools import product
import json
from pathlib import Path
import sys
from time import perf_counter
from uuid import UUID

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1]))
from src.sequence_investigation import investigate

FLOW = "extension-definition--fb9c968a-745b-4ade-9b25-c324172197f4"
EVENT = "extension-definition--4ca6de00-5b0d-45ef-a1dc-ea7279ea910e"
INCIDENT = "extension-definition--ef765651-680c-498d-9894-99799f2fa126"
TZ = datetime(2020, 1, 1, tzinfo=timezone.utc)
STAMP = "2020-01-01T00:00:00.000Z"
VIEWS = ("stix_semantic", "stix_profile", "attack_flow", "attack_flow_profile",
         "incident_event", "incident_event_profile")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def dump(data):
    return (json.dumps(data, sort_keys=True, indent=2) + "\n").encode()


def fixtures():
    for row in (ROOT / "FROZEN_SHA256SUMS.txt").read_text().splitlines():
        expected, filename = row.split("  ")
        assert sha((ROOT / filename).read_bytes()) == expected, filename
    return json.loads((ROOT / "FIXTURES.json").read_bytes())


def narrative(case):
    statements = []
    for e in case["events"]:
        start, end = e["interval"] or (None, None)
        interval = f" Recorded interval was [{start},{end}] seconds." if start is not None else ""
        statements.append(f'In incident {e["incident"]}, {e["actor"]} performed {e["technique"]} '
                          f'in occurrence {e["id"]} on {e["victim"]}.{interval}')
    for e in case["edges"]:
        statements.append(f'The account states {e["kind"]} between occurrence {e["source"]} '
                          f'and occurrence {e["target"]}, in that direction.')
    return statements


def facts(case):
    nid = len(case["events"])
    return ([dict(e, span=i) for i, e in enumerate(case["events"])],
            [dict(e, span=nid+i) for i, e in enumerate(case["edges"])])


def scope_edges(events, edges):
    scope = {e["id"]: e["incident"] for e in events}
    selected = [e for e in edges if scope[e["source"]] == scope[e["target"]]]
    strict = {(e["source"], e["target"]) for e in selected if e["kind"] == "before"}
    accepted = {(a, b) for a, b in strict if (b, a) not in strict}
    possible = strict | {(u, v) for e in selected if e["kind"] != "before"
                         for u, v in [(e["source"], e["target"]), (e["target"], e["source"])]}
    return accepted, possible, len(edges)-len(selected)


def query(events, edges, terms):
    accepted, possible, excluded = scope_edges(events, edges)
    mapping = {e["id"]: [e["technique"]] for e in events}
    rows = [dict(relation="BEFORE", relation_id=f"r{i}", source_event=a, target_event=b)
            for i, (a, b) in enumerate(sorted(accepted))]
    native = investigate(mapping, rows, terms)
    if native["known_witnesses"]:
        return "supported", excluded
    outgoing = defaultdict(set)
    for a, b in possible:
        outgoing[a].add(b)
    for a, bs in outgoing.items():
        for b in bs:
            for c in outgoing.get(b, ()):
                if len({a,b,c}) == 3 and [mapping[x][0] for x in (a,b,c)] == terms:
                    return "unresolved", excluded
    return "no-witness", excluded


def serialize(case, view):
    events, edges = facts(case)
    source = narrative(case)
    source_hash = sha(dump(source))
    objects = []

    def identifier(kind, name):
        value = hashlib.sha256(f"{case['id']}/{kind}/{name}".encode()).digest()
        return f"{kind}--{UUID(bytes=value[:16], version=4)}"

    def loc(span):
        return [{"source_name": "batch08-fixture", "external_id": f"{source_hash}:{span}"}]

    def add(kind, key, **fields):
        obj = dict(id=identifier(kind,key), type=kind, spec_version="2.1",
                   created=STAMP, modified=STAMP, **fields)
        objects.append(obj)
        return obj["id"]

    def rel(kind, a, b, span=None):
        extra = {"external_references": loc(span)} if span is not None else {}
        return add("relationship", str(len(objects)), relationship_type=kind,
                   source_ref=a, target_ref=b, **extra)

    tech = {t:add("attack-pattern",t,name=t,external_references=[{"source_name":"mitre-attack",
                "external_id":t}]) for t in sorted({e["technique"] for e in events})}
    people = {p:add("identity",p,name=p,identity_class="organization")
              for p in sorted({e[field] for e in events for field in ("actor","victim")})}
    incidents = {}
    ids = {}
    native_flow = view.startswith("attack_flow")
    native_event = view.startswith("incident_event")
    profile = view.endswith("profile")
    accepted, _, _ = scope_edges(events, edges)
    if view == "stix_semantic":
        for name in sorted({e["incident"] for e in events}):
            members = [e for e in events if e["incident"] == name]
            refs = {tech[e["technique"]] for e in members} | {people[e[k]] for e in members for k in ("actor","victim")}
            add("grouping", name, name=name, context="suspicious-activity", object_refs=sorted(refs))
    else:
        kind = "attack-action" if native_flow else "event" if native_event else "note"
        for e in events:
            ids[e["id"]] = identifier(kind,e["id"])
        asset = {v:add("attack-asset",v,name=v,object_ref=people[v],extensions={FLOW:{"extension_type":"new-sdo"}})
                 for v in sorted({e["victim"] for e in events})} if native_flow else {}
        for e in events:
            eid = e["id"]
            timing = [ (TZ + timedelta(seconds=n)).isoformat().replace("+00:00","Z")
                       for n in e["interval"]] if e["interval"] else []
            evidence = dict(external_references=loc(e["span"]))
            if native_flow:
                evidence.update(name=eid, technique_ref=tech[e["technique"]], technique_id=e["technique"],
                                asset_refs=[asset[e["victim"]]], extensions={FLOW:{"extension_type":"new-sdo"}})
                if timing:
                    evidence.update(zip(("execution_start","execution_end"),timing))
            elif native_event:
                evidence.update(name=eid,status="occurred",extensions={EVENT:{"extension_type":"new-sdo"}})
                nxt = [ids[b] for a,b in sorted(accepted) if a==eid]
                if nxt:
                    evidence["next_events_refs"] = nxt
                if timing:
                    evidence.update(zip(("start_time","end_time"),timing))
            else:
                evidence.update(abstract=eid,content=source[e["span"]], object_refs=[tech[e["technique"]]])
            add(kind, eid, **evidence)
        for name in sorted({e["incident"] for e in events}):
            members = [ids[e["id"]] for e in events if e["incident"]==name]
            if native_event:
                incidents[name] = add("incident", name, name=name, extensions={INCIDENT:{
                    "extension_type":"property-extension","determination":"confirmed",
                    "investigation_status":"new","event_refs":members}})
            elif native_flow:
                incidents[name] = add("attack-flow", name, name=name, scope="incident", start_refs=members,
                                      extensions={FLOW:{"extension_type":"new-sdo"}})
            else:
                incidents[name] = add("grouping",name,name=name,context="suspicious-activity",object_refs=members)
        for e in events:
            view_id = ids[e["id"]]
            if native_event:
                rel("affects",view_id,people[e["victim"]])
                # Event has no technique_ref. The general relationship is an explicit local crosswalk.
                rel("related-to",view_id,tech[e["technique"]])
            if profile:
                rel("x-cti-actor",view_id,people[e["actor"]])
                rel("x-cti-victim",view_id,people[e["victim"]])
                rel("x-cti-in-incident",view_id,incidents[e["incident"]])
        if profile:
            for e in edges:
                rel("x-cti-"+e["kind"],ids[e["source"]],ids[e["target"]],e["span"])
    return dict(type="bundle", id=identifier("bundle",view), objects=objects)


def deserialize(bundle, view, source_hash):
    objects = {o["id"]:o for o in bundle["objects"]}
    assert len(objects)==len(bundle["objects"])
    relationships = [o for o in objects.values() if o["type"]=="relationship"]

    def span(obj):
        digest, index = obj["external_references"][0]["external_id"].split(":")
        assert digest==source_hash
        return int(index)

    def links(t, a):
        return [r["target_ref"] for r in relationships if r["relationship_type"]==t and r["source_ref"]==a]

    def related(t,a):
        return [objects[b] for b in links(t,a)]

    profile = view.endswith("profile")
    names = {i:o.get("name",o.get("abstract")) for i,o in objects.items()}
    events = []
    edges = []
    for i,o in objects.items():
        if o["type"] not in ("event","note","attack-action"):
            continue
        incident, actor, victim, technique = None, None, None, None
        kind = o["type"]
        if profile:
            incident = related("x-cti-in-incident",i)[0]["name"]
            actor = related("x-cti-actor",i)[0]["name"]
            victim = related("x-cti-victim",i)[0]["name"]
        if kind=="event":
            if not profile:
                incident = next((j["name"] for j in objects.values() if j["type"]=="incident" and
                                 i in j["extensions"][INCIDENT].get("event_refs",[])),None)
                victim = related("affects",i)[0]["name"]
            technique = related("related-to",i)[0]["name"]
        elif kind=="attack-action":
            technique = objects[o["technique_ref"]]["name"]
            if not profile:
                victim = objects[o["asset_refs"][0]]["name"]
                incident = next((j["name"] for j in objects.values() if j["type"]=="attack-flow" and
                                 i in j.get("start_refs",[])), None)
        elif kind=="note":
            technique = objects[o["object_refs"][0]]["name"]
        timing = ("execution_start","execution_end") if kind=="attack-action" else ("start_time","end_time")
        interval = [int((datetime.fromisoformat(o[t])-TZ).total_seconds()) for t in timing] if timing[0] in o else None
        events.append(dict(id=names[i], technique=technique, incident=incident, actor=actor,
                           victim=victim, interval=interval, span=span(o)))
        if view=="incident_event":
            edges.extend(dict(source=names[i],target=names[b],kind="before",span=None)
                         for b in o.get("next_events_refs",[]))
    if profile:
        for r in relationships:
            kind=r["relationship_type"].removeprefix("x-cti-")
            if kind in ("before","overlap","unknown"):
                edges.append(dict(source=names[r["source_ref"]],target=names[r["target_ref"]],kind=kind,span=span(r)))
    return events, edges


def schema_checker(root):
    import jsonschema
    from referencing import Registry, Resource
    from referencing.jsonschema import DRAFT202012

    base = next(root.glob("cti-stix2-json-schemas-*/schemas"))
    documents = {p.relative_to(base).as_posix(): json.loads(p.read_bytes()) for p in base.rglob("*.json")}
    registry = Registry()
    for name, document in documents.items():
        resource = Resource.from_contents(document, default_specification=DRAFT202012)
        for scheme in ("http","https"):
            for branch in ("stix2.1","master","main"):
                registry = registry.with_resource(f"{scheme}://raw.githubusercontent.com/oasis-open/"
                                                  f"cti-stix2-json-schemas/{branch}/schemas/{name}",resource)
    extra = {k:json.loads((root/name).read_bytes()) for k,name in (
        ("flow","attack-flow.json"),("event",EVENT+".json"),("incident",INCIDENT+".json"))}
    registry = registry.with_resources((doc["$id"],Resource.from_contents(doc)) for doc in extra.values())
    def validate(bundle):
        failures = []
        container_failures = []
        bundle_schema = documents["common/bundle.json"]
        bundle_validator = jsonschema.validators.validator_for(bundle_schema)(bundle_schema, registry=registry)
        for error in bundle_validator.iter_errors(bundle):
            item = error.instance
            # Retain the upstream container's diagnostics separately from type-specific checks.
            kind = item.get("type") if isinstance(item, dict) else None
            branches = [leaf for leaf in error.context if leaf.validator == "oneOf"]
            reason = ("ambiguous common core branches" if any("valid under each" in leaf.message
                      for leaf in branches) else error.validator)
            container_failures.append(f"{error.json_path}: {kind or 'bundle'}: {reason}")
        for item in bundle["objects"]:
            kind=item["type"]
            if kind in ("attack-flow","attack-action","attack-asset"):
                schemas=[extra["flow"]]
            elif kind in ("event",):
                schemas=[extra["event"]]
            else:
                options=[f"{part}/{kind}.json" for part in ("common","sdos","sros")]
                schemas=[documents[name] for name in options if name in documents]
                if kind=="incident":
                    schemas.append(extra["incident"])
            if not schemas:
                failures.append(f"no schema for {kind}")
            for schema in schemas:
                validator=jsonschema.validators.validator_for(schema)(schema,registry=registry)
                failures.extend(f"{kind}: {e.json_path}: {e.message[:180]}"
                                for e in validator.iter_errors(item))
        return failures, container_failures
    return validate


def run(output, schemas):
    output.mkdir()
    report=[]
    validate = schema_checker(schemas) if schemas else None
    for case in fixtures():
        source = narrative(case)
        original, relations = facts(case)
        observed, excluded = query(original,relations,case["query"])
        assert observed==case["expected"]
        (output/(case["id"]+"-source.json")).write_bytes(dump(source))
        row = dict(id=case["id"], reference=case["expected"], cti=observed, cross_scope_excluded=excluded, views={})
        for view in VIEWS:
            start=perf_counter()
            data=dump(serialize(case,view))
            target=output/f"{case['id']}-{view}.json"
            target.write_bytes(data)
            decoded=json.loads(target.read_bytes())
            events, edges=deserialize(decoded,view,sha(dump(source)))
            evs={e["id"]:e for e in events}
            fields={k:sum(e["id"] in evs and evs[e["id"]][k]==e[k] for e in original
                          if e[k] is not None)
                    for k in ("technique","actor","victim","incident","interval","span")}
            evidence=set((r["source"],r["target"],r["kind"],r["span"]) for r in edges)
            verdict=query(events,edges,case["query"])[0] if events else "unresolved"
            if not view.endswith("profile") and verdict!="supported":
                verdict="unresolved"
            seconds=perf_counter()-start
            schema_errors, bundle_schema_errors = validate(decoded) if validate else (None, None)
            row["views"][view]=dict(bytes=len(data),sha256=sha(data),round_trip_bytes=dump(decoded)==data,
                expected_occurrences=len(original),occurrences=len(events),
                semantic_techniques=sum(o["type"]=="attack-pattern" for o in decoded["objects"]),
                semantic_identities=sum(o["type"]=="identity" for o in decoded["objects"]),
                field_matches=fields,field_eligible={k:sum(e[k] is not None for e in original) for k in fields},
                relation_rows=len(edges),source_bound_claims=sum(tuple(r[k] for k in ("source","target","kind","span"))
                                                          in evidence for r in relations),
                label=verdict, seconds=seconds,
                object_schema_errors=schema_errors,bundle_schema_errors=bundle_schema_errors)
        report.append(row)
    published = {}
    if validate:
        for name in ("example_2.1.json", "example_2.2.json"):
            path = schemas / name
            if path.is_file():
                example = json.loads(path.read_bytes())
                example_bundle = serialize(fixtures()[0], "incident_event")
                example_bundle["objects"] = [example]
                object_errors, bundle_errors = validate(example_bundle)
                published[name] = dict(sha256=sha(path.read_bytes()), type=example["type"],
                                       object_schema_errors=object_errors, bundle_schema_errors=bundle_errors)
    result={"cases":report,"schema_checks":"offline pinned registry" if validate else "not run",
            "published_examples":published}
    (output/"RESULTS.json").write_bytes(dump(result))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--schemas",type=Path)
    args=parser.parse_args()
    run(args.output,args.schemas)
