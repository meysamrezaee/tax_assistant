import os


def normalize(source):
    return (os.path.basename(source["file"]).lower(), source["page"])

def retrieval_recall(expected_sources, retrieved_sources):
    expected = {normalize(s) for s in expected_sources}
    retrieved = {normalize(s) for s in retrieved_sources}
    if not expected:
        return 0
    return len(expected & retrieved) / len(expected)

def retrieval_hit(expected_sources, retrieved_sources):
    expected = {normalize(s) for s in expected_sources}
    retrieved = {normalize(s) for s in retrieved_sources}
    return len(expected & retrieved) > 0