# Group 9 rehearsal — 4 minutes 30 seconds

Noor opens and closes (90 s). Bhakt covers verification and density (90 s). Muneeb covers pass order and campus routes (90 s). These are target times. Time two live rehearsals before presenting.

## Slide 1 — Noor · 20 seconds
Start with a student walking from SEECS to the Central Library. We need a route we can trust and an answer quickly. Our group tested three ways to solve that problem, then changed the costs to see when the answer breaks.

## Slide 2 — Noor · 50 seconds
Both Dijkstra versions settle the nearest vertex. The array checks every slot. The heap keeps candidates ordered, inserting a fresh pair when a distance improves. Older entries wait until they are popped and skipped. On a simple graph this gives the bound shown here. With arbitrary parallel edges, use the edge-based logarithm in the report. Bellman–Ford scans edges repeatedly, so it can correct earlier decisions and return a negative cycle. Its extra storage is linear, like the array. The heap can hold a linear number of entries in the edge count.

## Slide 3 — Bhakt · 40 seconds
All 470 tests passed, including tests that expect a wrong answer on invalid Dijkstra inputs. We cross-check with NetworkX and reconstruct every reported route. In the four-vertex example, vertex one is settled at cost one. Vertex two later improves it to minus five. Dijkstra never processes its outgoing edge again, so vertex three stays at three. Bellman–Ford scans again and finds minus three. The inequality on edge one to three exposes the error directly.

## Slide 4 — Bhakt · 50 seconds
Hold the graph at one thousand vertices and increase the fraction of possible directed edges. Each point is a median of ten calls after two warm-ups. Read the time scale logarithmically. At half a percent density the array is about thirty-four times slower. Even when every possible edge exists, it is still about one point eight times slower. Why? Only 4,612 of nearly a million edge visits lead to heap pushes, counting the source. The worst-case bound allows much more work. These timings describe one Python implementation and one seed at each setting.

## Slide 5 — Muneeb · 40 seconds
Each pass can carry a new label through many edges if those edges appear in the right order. With the path reversed, each useful edge appears too early and must wait for another pass. At two thousand vertices, ten passes became two thousand including detection. That is about five milliseconds versus 859. The graphs have equal vertex and edge counts, but the weights and topology also differ. A controlled follow-up would shuffle the same edge list.

## Slide 6 — Muneeb · 50 seconds
The full graph has 7,158 directed edges. We reviewed twenty apparent gaps, accepted fifteen links and corrected twelve entrances. Once the doors were placed accurately, the Library route took 6.7 minutes. Adding the path across the ground reduced it to 3.6. The map shows that actual computed route. The estimates assume constant speed. Delivery rebates introduce a different problem. From Zainab Hostel to Ghazali Hostel 2, Dijkstra returned 17.69 instead of 15.89 net units. Both greedy methods failed on 1,274 ordered trips. Bellman–Ford matched NetworkX. Map data © OpenStreetMap contributors, ODbL.

## Slide 7 — Noor · 20 seconds
Choose by the weight model first. For ordinary campus walks we recommend heap Dijkstra. If memory is tight, the array avoids duplicate queue entries. For delivery credits, Bellman–Ford handles negative costs and warns when a profitable cycle makes the optimum undefined.

## Viva practice

- Why can the heap contain more than V entries?
- Which step of the greedy proof needs non-negative weights?
- What does an unchanged pass prove?
- Why is the adverse case not a controlled permutation experiment?
- How would you validate walking times on campus?
