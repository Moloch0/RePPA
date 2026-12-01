# RePPA

**RePPA** stands for **Representative Partitioning with Pairwise
Admissibility**. It partitions a sparse reference graph into blocks, each with
one member selected as its representative. Every representative-to-member
assignment must satisfy the directed pairwise admissibility relation.

## Installation

Install a prebuilt Linux wheel from PyPI:

```bash
python -m pip install RePPA
```

For development, clone the repository and use an editable installation. C++
source or header changes require reinstalling so that the extension is rebuilt:

```bash
python -m pip install -e . --no-build-isolation
```

The C++ library supports normal CMake installation and package discovery:

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
cmake --install build --prefix /your/install/prefix
```

Consumers can then use `find_package(RePPA CONFIG REQUIRED)` and link
`RePPA::RePPA`.

The library has no sequence, structure, peptide, database, or artifact
semantics.  Its input is:

- an undirected sparse reference graph;
- two directed admissibility bits per reference edge, declaring whether either
  endpoint may represent the other;
- solver configuration for the pairwise precision/recall objective.

Its output is the selected representatives, one representative mapping per node, an exact
partition audit, and solver statistics.  The default solver is
Relax–Project–Refine (RPR).

## Sparse input contract

The native interface consumes symmetric CSR arrays:

- `offsets`: unsigned 64-bit row offsets;
- `nodes`: unsigned 32-bit neighboring node IDs;
- `admissibility`: one unsigned byte parallel to `nodes`;

For a CSR arc `source -> neighbor`, admissibility bit `0x01` means that
`source` may represent `neighbor`; bit `0x02` means that `neighbor` may
represent `source`. Reverse CSR arcs must contain the corresponding swapped
bits. Rows are strictly sorted, the graph is symmetric, and self-loops and
duplicate edges are rejected.

Python exposes the same boundary without PepClust-specific objects:

```python
from reppa import partition_csr

result = partition_csr(
    offsets,
    nodes,
    admissibility,
    recall_weight="1/2",
    min_delta="1/100",
    threads=8,
    max_epochs=5,
    initialization="asc",
    validate_input=True,
)
```

`validate_input=True` is the safe default and verifies the complete CSR
contract. For an immutable CSR already validated during a controlled export,
`validate_input=False` selects trusted-input mode: it retains constant-time
array shape and size checks, but skips the full offset, arc, reverse-arc, and
admissibility-symmetry scan. Invalid trusted input can violate native solver
preconditions, so this mode must not be used for arbitrary caller data.

`result` contains `representatives`, `representative_of`, `audit`, `rounds`, and `provenance`.
The audit and every round expose the exact optimized `objective` in addition
to pairwise precision, recall, and F1.
