# Annotated sources

The numbered references support the [comparison](COMPARISON.md), [software review](SOFTWARE_REVIEW.md) and [planned study](PROTOCOL.md). This is a focused review of primary research, engineering books and implementation specifications. We selected works that explain a measured endpoint, supply an independent baseline or constrain a software decision. The systems papers span different kernels, hardware and workloads. The project does not pool their measurements.

## Measurement and algorithms

1. Linux kernel maintainers. [Pressure Stall Information](https://docs.kernel.org/accounting/psi.html). See the definitions of some, full, recent averages, cumulative microseconds and pressure monitors. These define the two time scales in the private pilot.
2. R. E. Tarjan (1972). [Depth-First Search and Linear Graph Algorithms](https://www.cs.cmu.edu/~cdm/resources/Tarjan1972-sccs.pdf). SIAM Journal on Computing 1(2), 146–160. The strong-component result gives the general directed-graph baseline.
3. NetworkX developers. [Strongly connected components](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.components.strongly_connected_components.html). The documentation describes iterative Tarjan traversal. The research script uses 3.7 outside the runtime.
4. P. Li and colleagues (2005). [Pulse, a dynamic deadlock detection mechanism using speculative execution](https://www.usenix.org/conference/2005-usenix-annual-technical-conference/pulse-dynamic-deadlock-detection-mechanism-using). USENIX Annual Technical Conference. Abstract and evaluation supply the detection-time endpoint and cases.
5. Linux kernel maintainers. [Runtime locking correctness validator](https://docs.kernel.org/locking/lockdep-design.html). Lock classes and dependencies explain the distinction between a potential lock-order problem and a current wait.
6. D. Lo and colleagues (2015). [Heracles, improving resource efficiency at scale](https://research.google/pubs/heracles-improving-resource-efficiency-at-scale/). ISCA. The paper pairs a utilization objective with a latency constraint.
7. J. Fried and colleagues (2020). [Caladan, mitigating interference at microsecond timescales](https://www.usenix.org/conference/osdi20/presentation/fried). OSDI. Its colocated workloads show why the controller's response timescale matters.
8. Linux kernel maintainers. [Control Group v2](https://docs.kernel.org/admin-guide/cgroup-v2.html). See CPU weight, memory high, device weight, hierarchy and delegation before interpreting the lab records.

## Books and software engineering

9. B. Gregg (2020). [Systems Performance, Enterprise and the Cloud, second edition](https://www.brendangregg.com/systems-performance-2nd-edition-book.html), chapter 2. The author's [USE method](https://www.brendangregg.com/usemethod.html) separates utilization, saturation and errors. The CPU comparison exercises that distinction.
10. R. and A. Arpaci-Dusseau. [Operating Systems, Three Easy Pieces, chapter 32](https://pages.cs.wisc.edu/~remzi/OSTEP/threads-deadlock.pdf). See deadlock conditions, prevention by ordering, and detection and recovery. These inform the lock fixture and its limitations.
11. B. Beyer, C. Jones, J. Petoff and N. Murphy, editors (2016). [Site Reliability Engineering, chapter 6](https://sre.google/sre-book/monitoring-distributed-systems/). Latency, traffic, errors and saturation guide the next experiment and the distinction between symptoms and causes.
12. T. Winters, T. Manshreck and H. Wright, editors (2020). [Software Engineering at Google, chapter 12](https://abseil.io/resources/swe-book/html/ch12.html). Behavior-focused tests inform the inventory and actuator regression cases.
13. J. Saltzer and M. Schroeder (1975). [The Protection of Information in Computer Systems](https://web.mit.edu/Saltzer/www/publications/protection/). Least privilege, complete mediation and fail-safe defaults guide the admission review.
14. Linux man-pages. [fsync](https://man7.org/linux/man-pages/man2/fsync.2.html). File and directory durability have different requirements. Compare the actuator journal sequence to those guarantees.
15. SQLite. [Atomic Commit](https://www.sqlite.org/atomiccommit.html). Transaction boundaries and failure assumptions apply to each local database. A cgroup write is a separate side effect.
16. Python documentation. [Resource usage](https://docs.python.org/3/library/resource.html#resource.getrusage). RUSAGE_CHILDREN includes terminated children whose status has been collected. The measurement subtracts prior child CPU time.
