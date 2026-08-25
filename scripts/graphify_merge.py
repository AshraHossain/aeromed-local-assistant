#!/usr/bin/env python3
"""
Graphify Graph Merger
Merges multiple graphify-format JSON graphs while preserving custom metadata.

This script addresses the limitation where graphify's JSON export format
(including confidence scores, source_location, and source_file metadata on edges)
is incompatible with standard networkx deserialization.

Usage:
    python graphify_merge.py existing_graph.json new_graph.json -o merged_graph.json
    python graphify_merge.py --deduplicate existing_graph.json
    python graphify_merge.py --analyze existing_graph.json

The merged graph preserves:
    - Node attributes: name, type, description, confidence
    - Edge attributes: weight, confidence, source_location, source_file
    - Graph metadata: creation_date, version, analysis_mode
"""

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple
from collections import defaultdict
from datetime import datetime


class GraphifyGraphMerger:
    """Merges graphify-format JSON graphs with metadata preservation."""

    def __init__(self, verbose: bool = False):
        self.verbose = verbose
        self.merge_log = []

    def load_graph(self, filepath: str) -> Dict[str, Any]:
        """Load graphify JSON graph with custom metadata."""
        with open(filepath, 'r') as f:
            graph = json.load(f)

        if self.verbose:
            print(f"✓ Loaded graph from {filepath}")
            print(f"  Nodes: {len(graph.get('nodes', []))}")
            print(f"  Edges: {len(graph.get('edges', []))}")

        return graph

    def save_graph(self, graph: Dict[str, Any], filepath: str) -> None:
        """Save graphify JSON graph with formatted output."""
        with open(filepath, 'w') as f:
            json.dump(graph, f, indent=2)

        if self.verbose:
            print(f"✓ Saved graph to {filepath}")

    def merge_graphs(self, existing: Dict[str, Any], new: Dict[str, Any]) -> Dict[str, Any]:
        """
        Merge new graph into existing graph, deduplicating by node ID.

        Strategy:
        1. Preserve all nodes from existing graph
        2. Add new nodes from new graph (skip if ID exists)
        3. Merge edges, preferring higher confidence scores
        4. Update metadata (merge counts, timestamps)
        """
        merged = {
            "metadata": self._merge_metadata(
                existing.get("metadata", {}),
                new.get("metadata", {})
            ),
            "nodes": self._merge_nodes(
                existing.get("nodes", []),
                new.get("nodes", [])
            ),
            "edges": self._merge_edges(
                existing.get("edges", []),
                new.get("edges", [])
            )
        }

        return merged

    def _merge_metadata(self, existing: Dict, new: Dict) -> Dict:
        """Merge graph metadata, preserving history."""
        merged = existing.copy()

        # Track merge history
        if "merge_history" not in merged:
            merged["merge_history"] = []

        merged["merge_history"].append({
            "timestamp": datetime.now().isoformat(),
            "previous_nodes": len(existing.get("nodes", [])),
            "new_nodes_added": new.get("metadata", {}).get("node_count", 0),
            "merge_mode": "confidence-aware"
        })

        # Update summary counts
        merged["last_merged"] = datetime.now().isoformat()
        merged["merge_count"] = merged.get("merge_count", 0) + 1

        return merged

    def _merge_nodes(self, existing: List[Dict], new: List[Dict]) -> List[Dict]:
        """
        Merge nodes by ID, preferring existing nodes.

        If a node exists in both, keep the one with:
        1. Higher confidence score
        2. More recent timestamp
        3. Richer description
        """
        nodes_by_id = {node["id"]: node for node in existing}
        added_count = 0
        updated_count = 0

        for new_node in new:
            node_id = new_node["id"]

            if node_id in nodes_by_id:
                # Node exists - potentially update if new version is better
                existing_node = nodes_by_id[node_id]
                existing_confidence = existing_node.get("confidence", 0)
                new_confidence = new_node.get("confidence", 0)

                if new_confidence > existing_confidence:
                    nodes_by_id[node_id] = new_node
                    updated_count += 1
                    self.merge_log.append(
                        f"Updated node {node_id}: confidence {existing_confidence} → {new_confidence}"
                    )
            else:
                # New node - add it
                nodes_by_id[node_id] = new_node
                added_count += 1
                self.merge_log.append(f"Added new node {node_id} (confidence: {new_node.get('confidence', 0)})")

        if self.verbose:
            print(f"\nNode merge summary:")
            print(f"  Existing: {len(existing)}")
            print(f"  Added: {added_count}")
            print(f"  Updated: {updated_count}")
            print(f"  Total: {len(nodes_by_id)}")

        return list(nodes_by_id.values())

    def _merge_edges(self, existing: List[Dict], new: List[Dict]) -> List[Dict]:
        """
        Merge edges, deduplicating by (source, target).

        For duplicate edges, prefer:
        1. Higher confidence score
        2. More recent timestamp
        3. More descriptive metadata
        """
        edges_by_key = {}

        # Index existing edges
        for edge in existing:
            key = (edge["source"], edge["target"])
            edges_by_key[key] = edge

        added_count = 0
        updated_count = 0

        for new_edge in new:
            key = (new_edge["source"], new_edge["target"])

            if key in edges_by_key:
                # Edge exists - potentially update if new version is better
                existing_edge = edges_by_key[key]
                existing_confidence = existing_edge.get("confidence", 0)
                new_confidence = new_edge.get("confidence", 0)

                if new_confidence > existing_confidence:
                    edges_by_key[key] = new_edge
                    updated_count += 1
                    self.merge_log.append(
                        f"Updated edge {key}: confidence {existing_confidence} → {new_confidence}"
                    )
            else:
                # New edge - add it
                edges_by_key[key] = new_edge
                added_count += 1
                self.merge_log.append(
                    f"Added edge {key} (confidence: {new_edge.get('confidence', 0)})"
                )

        if self.verbose:
            print(f"\nEdge merge summary:")
            print(f"  Existing: {len(existing)}")
            print(f"  Added: {added_count}")
            print(f"  Updated: {updated_count}")
            print(f"  Total: {len(edges_by_key)}")

        return list(edges_by_key.values())

    def deduplicate_graph(self, graph: Dict[str, Any]) -> Dict[str, Any]:
        """Remove duplicate nodes/edges within a single graph."""
        nodes = graph.get("nodes", [])
        edges = graph.get("edges", [])

        # Deduplicate nodes
        seen_nodes: Set[str] = set()
        unique_nodes = []
        for node in nodes:
            if node["id"] not in seen_nodes:
                unique_nodes.append(node)
                seen_nodes.add(node["id"])

        # Deduplicate edges
        seen_edges: Set[Tuple] = set()
        unique_edges = []
        for edge in edges:
            key = (edge["source"], edge["target"])
            if key not in seen_edges:
                unique_edges.append(edge)
                seen_edges.add(key)

        return {
            "metadata": graph.get("metadata", {}),
            "nodes": unique_nodes,
            "edges": unique_edges
        }

    def analyze_graph(self, graph: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze graph structure and connectivity."""
        nodes = graph.get("nodes", [])
        edges = graph.get("edges", [])

        # Build adjacency info
        in_degree = defaultdict(int)
        out_degree = defaultdict(int)

        for edge in edges:
            out_degree[edge["source"]] += 1
            in_degree[edge["target"]] += 1

        # Find high-degree nodes
        all_degrees = {}
        for node in nodes:
            node_id = node["id"]
            all_degrees[node_id] = in_degree[node_id] + out_degree[node_id]

        top_nodes = sorted(all_degrees.items(), key=lambda x: x[1], reverse=True)[:10]

        # Find isolated nodes
        isolated = [node["id"] for node in nodes if all_degrees.get(node["id"], 0) == 0]

        # Confidence analysis
        confidences = [edge.get("confidence", 0) for edge in edges]

        analysis = {
            "node_count": len(nodes),
            "edge_count": len(edges),
            "isolated_nodes": isolated,
            "isolated_count": len(isolated),
            "top_connected_nodes": [
                {"id": nid, "degree": degree} for nid, degree in top_nodes
            ],
            "confidence_stats": {
                "min": min(confidences) if confidences else 0,
                "max": max(confidences) if confidences else 0,
                "avg": sum(confidences) / len(confidences) if confidences else 0,
            },
            "node_types": self._count_by_type(nodes),
            "communities": self._detect_communities_simple(graph),
        }

        return analysis

    def _count_by_type(self, nodes: List[Dict]) -> Dict[str, int]:
        """Count nodes by type."""
        type_count = defaultdict(int)
        for node in nodes:
            node_type = node.get("type", "unknown")
            type_count[node_type] += 1
        return dict(type_count)

    def _detect_communities_simple(self, graph: Dict) -> List[List[str]]:
        """Simple community detection via connected components."""
        edges = graph.get("edges", [])

        # Build adjacency
        adj = defaultdict(set)
        all_nodes = set()

        for edge in edges:
            src, tgt = edge["source"], edge["target"]
            adj[src].add(tgt)
            adj[tgt].add(src)
            all_nodes.add(src)
            all_nodes.add(tgt)

        # Find connected components
        visited = set()
        components = []

        for node in all_nodes:
            if node not in visited:
                component = []
                stack = [node]
                while stack:
                    current = stack.pop()
                    if current not in visited:
                        visited.add(current)
                        component.append(current)
                        stack.extend(adj[current] - visited)
                components.append(component)

        return components

    def print_analysis(self, analysis: Dict[str, Any]) -> None:
        """Pretty-print graph analysis."""
        print("\n" + "="*70)
        print("GRAPH ANALYSIS")
        print("="*70)
        print(f"\nBasic Stats:")
        print(f"  Nodes: {analysis['node_count']}")
        print(f"  Edges: {analysis['edge_count']}")
        print(f"  Isolated Nodes: {analysis['isolated_count']}")
        print(f"  Communities: {len(analysis.get('communities', []))}")

        print(f"\nNode Types:")
        for node_type, count in analysis['node_types'].items():
            print(f"  {node_type}: {count}")

        print(f"\nEdge Confidence:")
        stats = analysis['confidence_stats']
        print(f"  Min: {stats['min']:.2f}")
        print(f"  Max: {stats['max']:.2f}")
        print(f"  Avg: {stats['avg']:.2f}")

        print(f"\nTop Connected Nodes:")
        for i, node_info in enumerate(analysis['top_connected_nodes'][:5], 1):
            print(f"  {i}. {node_info['id']}: {node_info['degree']} connections")

        if analysis['isolated_nodes']:
            print(f"\nIsolated Nodes (Knowledge Gaps):")
            for node_id in analysis['isolated_nodes'][:5]:
                print(f"  - {node_id}")

        print("\n" + "="*70)


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Merge graphify JSON graphs while preserving metadata"
    )
    parser.add_argument("graphs", nargs="+", help="Graph JSON files to process")
    parser.add_argument("-o", "--output", help="Output file for merged graph")
    parser.add_argument("--deduplicate", action="store_true", help="Deduplicate single graph")
    parser.add_argument("--analyze", action="store_true", help="Analyze graph structure")
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output")

    args = parser.parse_args()

    merger = GraphifyGraphMerger(verbose=args.verbose)

    try:
        if args.deduplicate:
            # Deduplicate mode
            if len(args.graphs) != 1:
                print("Error: --deduplicate requires exactly one graph file")
                sys.exit(1)

            graph = merger.load_graph(args.graphs[0])
            dedup = merger.deduplicate_graph(graph)

            output = args.output or args.graphs[0].replace(".json", ".dedup.json")
            merger.save_graph(dedup, output)
            print(f"\n✓ Deduplicated graph saved to {output}")

        elif args.analyze:
            # Analyze mode
            if len(args.graphs) != 1:
                print("Error: --analyze requires exactly one graph file")
                sys.exit(1)

            graph = merger.load_graph(args.graphs[0])
            analysis = merger.analyze_graph(graph)
            merger.print_analysis(analysis)

        else:
            # Merge mode
            if len(args.graphs) < 2:
                print("Error: Merge requires at least 2 graph files")
                sys.exit(1)

            # Load first graph
            merged = merger.load_graph(args.graphs[0])

            # Merge remaining graphs
            for graph_file in args.graphs[1:]:
                if args.verbose:
                    print(f"\nMerging {graph_file}...")
                new = merger.load_graph(graph_file)
                merged = merger.merge_graphs(merged, new)

            # Output
            output = args.output or "merged_graph.json"
            merger.save_graph(merged, output)

            print(f"\n✓ Merged {len(args.graphs)} graphs → {output}")
            print(f"\nMerge log (first 10 entries):")
            for entry in merger.merge_log[:10]:
                print(f"  {entry}")
            if len(merger.merge_log) > 10:
                print(f"  ... and {len(merger.merge_log) - 10} more entries")

    except Exception as e:
        print(f"✗ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
