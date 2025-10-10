import random
import networkx as nx
from collections import defaultdict
from flask import Flask, render_template, request

app = Flask(__name__)

# Generate a random DNA sequence
def generate_random_dna(length):
    return ''.join(random.choices('ACGT', k=length))

# Simulate DNA sequencing reads
def simulate_reads(sequence, read_length, n_reads):
    reads = []
    for _ in range(n_reads):
        start = random.randint(0, len(sequence) - read_length)
        reads.append(sequence[start:start+read_length])
    return reads

# Create k-mers from the sequencing reads
def build_kmers(reads, k):
    kmers = []
    for read in reads:
        for i in range(len(read) - k + 1):
            kmers.append(read[i:i + k])
    return kmers

# Build a De Bruijn graph using k-mers
def build_debruijn_graph(kmers):
    graph = nx.DiGraph()
    for kmer in kmers:
        prefix, suffix = kmer[:-1], kmer[1:]
        graph.add_edge(prefix, suffix)
    return graph

# Find Eulerian path or circuit in the De Bruijn graph
def find_eulerian_path(graph):
    in_degrees = defaultdict(int)
    out_degrees = defaultdict(int)
    for u, v in graph.edges():
        out_degrees[u] += 1
        in_degrees[v] += 1
    start, end = None, None
    for node in set(list(in_degrees.keys()) + list(out_degrees.keys())):
        outdg = out_degrees.get(node, 0)
        indg = in_degrees.get(node, 0)
        if outdg - indg == 1:
            start = node
        elif indg - outdg == 1:
            end = node
    if start and end:
        graph.add_edge(end, start)
        circuit = list(nx.eulerian_circuit(graph, source=end))
        idx = circuit.index((end, start))
        path = circuit[idx+1:] + circuit[:idx]
    else:
        path = list(nx.eulerian_circuit(graph))
    return path

# Assemble DNA sequence from the Eulerian path
def assemble_sequence_from_path(path):
    assembled = path[0][0]
    for _, next_node in path:
        assembled += next_node[-1]
    return assembled

# Genome assembly workflow
def assemble_genome_workflow(dna_length=100, read_length=25, n_reads=50, k=15):
    original_seq = generate_random_dna(dna_length)
    reads = simulate_reads(original_seq, read_length, n_reads)
    kmers = build_kmers(reads, k)
    dbg = build_debruijn_graph(kmers)
    try:
        eulerian_path = find_eulerian_path(dbg)
        assembled_seq = assemble_sequence_from_path(eulerian_path)
        return {
            "original_sequence": original_seq,
            "assembled_sequence": assembled_seq,
            "assembly_successful": original_seq in assembled_seq or assembled_seq in original_seq
        }
    except Exception as e:
        return {"error": str(e)}

# Route to render HTML page
@app.route("/", methods=["GET"])
def index():
    dna_length = int(request.args.get("dna_length", 100))
    read_length = int(request.args.get("read_length", 25))
    n_reads = int(request.args.get("n_reads", 50))
    k = int(request.args.get("k", 15))
    result = assemble_genome_workflow(dna_length, read_length, n_reads, k)
    return render_template("result.html", result=result, params={
        "dna_length": dna_length,
        "read_length": read_length,
        "n_reads": n_reads,
        "k": k,
    })

# Additional route to render the RORO template
@app.route("/roro", methods=["GET"])
def roro():
    return render_template("RORO/index.html")

if __name__ == "__main__":
    # Bind to 0.0.0.0 to allow access from other devices on the same network
    app.run(host="0.0.0.0", port=5000)
