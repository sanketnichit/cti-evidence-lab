#!/usr/bin/env python3
"""Read-only structural audit of an EXTRACTOR evidence tar.gz; requires Graphviz dot."""
import argparse
import collections
import hashlib
import json
import pathlib
import subprocess
import tarfile


def audit(path):
    with tarfile.open(path, 'r:gz') as archive:
        data = {}
        for member in archive.getmembers():
            if member.isfile():
                name = pathlib.PurePosixPath(member.name).name
                if name in data:
                    raise ValueError('Duplicate archive basename: ' + name)
                data[name] = archive.extractfile(member).read()
    expected = {}
    for line in data['SHA256SUMS'].decode().splitlines():
        digest, name = line.split(maxsplit=1)
        if name in expected:
            raise ValueError('Duplicate checksum entry: ' + name)
        expected[name] = digest
    if set(expected) != set(data) - {'SHA256SUMS'}:
        raise ValueError('Checksum coverage mismatch')
    for name, digest in expected.items():
        if hashlib.sha256(data[name]).hexdigest() != digest:
            raise ValueError('Checksum mismatch: ' + name)
    run = subprocess.run(['dot', '-Tjson'], input=data['asyncrat.dot'], capture_output=True, check=True)
    graph = json.loads(run.stdout)
    nodes = {n['_gvid']: n['name'] for n in graph['objects']}
    edges = graph['edges']
    nums = collections.Counter(int(e['label'].split(':', 1)[0]) for e in edges)
    log = data['execution.log'].decode('utf-8', errors='replace')
    image = json.loads(data['docker-image.json'])[0]
    state = json.loads(data['container-state.json'])
    return {
        'archive_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        'verified_manifest_entries': len(expected),
        'graphviz_version': subprocess.run(['dot','-V'],capture_output=True,text=True,check=True).stderr.strip(),
        'source_revision': data['revision.txt'].decode().strip(),
        'reported_source_status': data['source-status.txt'].decode().strip(),
        'reported_model_sha256': data['model-sha256.txt'].decode().split()[0],
        'reported_image_id': image['Id'],
        'reported_container_state': state,
        'dot_sha256': hashlib.sha256(data['asyncrat.dot']).hexdigest(),
        'graph': {
            'directed': graph['directed'],
            'unique_vertices': len(nodes),
            'edges_including_parallel_edges': len(edges),
            'self_loop_edges': sum(e['tail'] == e['head'] for e in edges),
            'edges_with_literal_asterisk_in_either_endpoint': sum('*' in nodes[e['tail']] or '*' in nodes[e['head']] for e in edges),
            'edges_with_literal_asterisk_in_both_endpoints': sum('*' in nodes[e['tail']] and '*' in nodes[e['head']] for e in edges),
            'distinct_numeric_edge_labels': len(nums),
            'numeric_labels_used_more_than_once': sum(v > 1 for v in nums.values()),
            'unique_directed_endpoint_pairs': len({(e['tail'], e['head']) for e in edges}),
            'unique_endpoint_action_triples': len({(e['tail'],e['head'],e['label'].split(': ',1)[-1]) for e in edges}),
            'vertices_without_node_type_attribute': sum('node_type' not in n for n in graph['objects']),
        },
        'log': {'sentence_records': log.count('*****sentence:'), 'new_exception_markers': log.count('##### NEW Exception:'), 'exception_banner_markers': log.count('**************** EXCEPTION ****************'), 'traceback_markers': log.count('Traceback')},
        'limitations': ['Manifest verifies internal consistency, not authenticity or provenance.', 'Model weights and Docker image bytes not included; their reported hashes are not independently recomputed.', 'Literal asterisk counts are structural, not a semantic classification of wildcard behavior.', 'Numeric labels are not assumed to be timestamps or occurrence IDs.', 'Structural counts do not establish source-supported or unsupported incident sequences.']
    }

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive', type=pathlib.Path)
    args = p.parse_args()
    print(json.dumps(audit(args.archive), indent=2))
