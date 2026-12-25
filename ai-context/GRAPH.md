# Local architecture index

From the repository root in an isolated Python environment, run

    python -m pip install graphifyy==0.9.133
    python tools/local_graph.py > graph.local.json

The [Graphify project](https://github.com/Graphify-Labs/graphify) supplies Python and Rust parsers. The script indexes direct source files under gp1_demo, tools, tests and actuator/src. A separate path index covers Markdown, SQL, PlantUML and Mermaid under documentation and ai-context. Its links are literal Markdown references. No semantic model, remote indexing, generated exports, telemetry, credentials or notebook output are required. Keep the generated file local.

Example review question: how does an application snapshot reach the detector? The graph shows diagnose calling load_json and evaluate. Source inspection confirms evaluate invokes the Rust binary over stdin. Graphify identifies detect and its Rust tests separately. A cross-language call, shared database, URL route or timing guarantee must be checked against code and integration tests. Counts describe this index only.
