Task 2: Chess Bot

Approach:-
This bot is a pure-Python alpha-beta chess engine built with python-chess, designed to maximize search depth and tactical accuracy within the 1.0 s/move, 1-CPU sandbox limit without using any external engines, opening books, tablebases, or position-keyed lookup tables.

- Search: Iterative deepening Negamax with Alpha-Beta pruning, Null-Move Pruning, Late Move Reductions (LMR), and check extensions.
- Tactical Stability: Quiescence search (captures and promotions with delta pruning) to prevent horizon-effect blunders.
- Move Ordering: Principal Variation (PV) move from the previous iteration, MVV-LVA capture ordering, promotion priority, Killer Move heuristic (2 slots per ply), and History heuristic.
- Evaluation: PeSTO-inspired tapered evaluation interpolating between midgame and endgame Piece-Square Tables (PSTs) based on remaining non-pawn material, plus a bishop-pair bonus.
- Time & Fault Safety: Periodic clock checks enforce a strict 0.85 s cutoff, with a legal-move fallback guaranteeing zero timeouts or illegal moves.

- References: 
PeSTO piece-square table values (Ronald Friederich, Chess Programming Wiki).

