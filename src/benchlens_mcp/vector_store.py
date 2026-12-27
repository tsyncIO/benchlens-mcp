from __future__ import annotations

import json
from pathlib import Path

import chromadb

from benchlens_mcp.schemas import KnownIssueMatch


def query_issues_chroma(
    issues_path: Path,
    query_text: str,
    top_k: int = 5,
    collection_name: str = "benchlens_known_issues",
) -> list[KnownIssueMatch]:
    """Index known_issues.json into an ephemeral ChromaDB collection and run similarity search."""
    raw_issues = json.loads(issues_path.read_text(encoding="utf-8"))
    if not raw_issues or not query_text.strip():
        return []

    client = chromadb.Client()
    collection = client.get_or_create_collection(name=collection_name)

    if collection.count() == 0:
        collection.add(
            ids=[item["issue_id"] for item in raw_issues],
            documents=[
                f"{item.get('title', '')}. {item.get('summary', '')} Tags: {' '.join(item.get('tags', []))}"
                for item in raw_issues
            ],
            metadatas=[
                {
                    "issue_id": item["issue_id"],
                    "title": item["title"],
                    "summary": item["summary"],
                    "mitigation": item["mitigation"],
                }
                for item in raw_issues
            ],
        )

    res = collection.query(query_texts=[query_text], n_results=min(top_k, len(raw_issues)))
    metadatas = (res.get("metadatas") or [[]])[0]
    distances = (res.get("distances") or [[]])[0]

    matches: list[KnownIssueMatch] = []
    for meta, dist in zip(metadatas, distances):
        score = round(max(0.0, min(1.0, 1.0 / (1.0 + float(dist)))), 2)
        matches.append(
            KnownIssueMatch(
                issue_id=str(meta["issue_id"]),
                title=str(meta["title"]),
                score=score,
                summary=str(meta["summary"]),
                mitigation=str(meta["mitigation"]),
            )
        )
    return matches
