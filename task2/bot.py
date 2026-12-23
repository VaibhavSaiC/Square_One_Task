from __future__ import annotations

import time
import chess



# Time & Search Constants
TIME_LIMIT = 0.85          # Hard cutoff in seconds (strictly < 1.0s limit)
MAX_DEPTH = 16
INF = 100_000
MATE_SCORE = 50_000
CHECK_INTERVAL = 1024      # Check clock every N nodes


# Tapered Evaluation Tables (PeSTO-inspired, White perspective: a8=0 .. h1=63)
MG_VALUE = {
    chess.PAWN: 82,
    chess.KNIGHT: 337,
    chess.BISHOP: 365,
    chess.ROOK: 477,
    chess.QUEEN: 1025,
    chess.KING: 0,
}

EG_VALUE = {
    chess.PAWN: 94,
    chess.KNIGHT: 281,
    chess.BISHOP: 297,
    chess.ROOK: 512,
    chess.QUEEN: 936,
    chess.KING: 0,
}

PHASE_WEIGHT = {
    chess.PAWN: 0,
    chess.KNIGHT: 1,
    chess.BISHOP: 1,
    chess.ROOK: 2,
    chess.QUEEN: 4,
    chess.KING: 0,
}
MAX_PHASE = 24

# Piece-Square Tables defined from rank 8 (top) down to rank 1 (bottom)
_MG_PST_RAW = {
    chess.PAWN: [
         0,   0,   0,   0,   0,   0,   0,   0,
        98, 134,  61,  95,  68, 126,  34, -11,
        -6,   7,  26,  31,  65,  56,  25, -20,
       -14,  13,   6,  21,  23,  12,  17, -23,
       -27,  -2,  -5,  12,  17,   6,  10, -25,
       -26,  -4,  -4, -10,   3,   3,  33, -12,
       -35,  -1, -20, -23, -15,  24,  38, -22,
         0,   0,   0,   0,   0,   0,   0,   0,
    ],
    chess.KNIGHT: [
      -167, -89, -34, -49,  61, -97, -15,-107,
       -73, -41,  72,  36,  23,  62,   7, -17,
       -47,  60,  37,  65,  84, 129,  73,  44,
        -9,  17,  19,  53,  37,  69,  18,  22,
       -13,   4,  16,  13,  28,  19,  21,  -8,
       -23,  -9,  12,  10,  19,  17,  25, -16,
       -29, -53, -12,  -3,  -1,  18, -14, -19,
      -105, -21, -58, -33, -17, -28, -19, -23,
    ],
    chess.BISHOP: [
       -29,   4, -82, -37, -25, -42,   7,  -8,
       -26,  16, -18, -13,  30,  59,  18, -47,
       -16,  37,  43,  40,  35,  50,  37,  -2,
        -4,   5,  19,  50,  37,  37,   7,  -2,
        -6,  13,  13,  26,  34,  12,  10,   4,
         0,  15,  15,  15,  14,  27,  18,  10,
         4,  15,  16,   0,   7,  21,  33,   1,
       -33,  -3, -14, -21, -13, -12, -39, -21,
    ],
    chess.ROOK: [
        32,  42,  32,  51,  63,   9,  31,  43,
        27,  32,  58,  62,  80,  67,  26,  44,
        -5,  19,  26,  36,  17,  45,  61,  16,
       -24, -11,   7,  26,  24,  35,  -8, -20,
       -36, -26, -12,  -1,   9,  -7,   6, -23,
       -45, -25, -16, -17,   3,   0,  -5, -33,
       -44, -16, -20,  -9,  -1,  11,  -6, -71,
       -19, -13,   1,  17,  16,   7, -37, -26,
    ],
    chess.QUEEN: [
       -28,   0,  29,  12,  59,  44,  43,  45,
       -24, -39,  -5,   1, -16,  57,  28,  54,
       -13, -17,   7,   8,  29,  56,  47,  57,
       -27, -27, -16, -16,  -1,  17,  -2,   1,
        -9, -26,  -9, -10,  -2,  -4,   3,  -3,
       -14,   2, -11,  -2,  -5,   2,  14,   5,
       -35,  -8,  11,   2,   8,  15,  -3,   1,
        -1, -18,  -9,  10, -15, -25, -31, -50,
    ],
    chess.KING: [
       -65,  23,  16, -15, -56, -34,   2,  13,
        29,  -1, -20,  -7,  -8,  -4, -38, -29,
        -9,  24,   2, -16, -20,   6,  22, -22,
       -17, -20, -12, -27, -30, -25, -14, -36,
       -49,  -1, -27, -39, -46, -44, -33, -51,
       -14, -14, -22, -46, -44, -30, -15, -27,
         1,   7,  -8, -64, -43, -16,   9,   8,
       -15,  36,  12, -54,   8, -28,  24,  14,
    ],
}

_EG_PST_RAW = {
    chess.PAWN: [
         0,   0,   0,   0,   0,   0,   0,   0,
       178, 173, 158, 134, 147, 132, 165, 187,
        94, 100,  85,  67,  56,  53,  82,  84,
        32,  24,  13,   5,  -2,   4,  17,  17,
        13,   9,  -3,  -7,  -7,  -8,   3,  -1,
         4,   7,  -6,   1,   0,  -5,  -1,  -8,
        13,   8,   8,  10,  13,   0,   2,  -7,
         0,   0,   0,   0,   0,   0,   0,   0,
    ],
    chess.KNIGHT: [
       -58, -38, -13, -28, -31, -27, -63, -99,
       -25,  -8, -25,  -2,  -9, -25, -24, -52,
       -24, -20,  10,   9,  -1,  -9, -19, -41,
       -17,   3,  22,  22,  22,  11,   8, -18,
       -18,  -6,  16,  25,  16,  17,   4, -18,
       -23,  -3,  -1,  15,  10,  -3, -20, -22,
       -42, -20, -10,  -5,  -2, -20, -23, -44,
       -29, -51, -23, -15, -22, -18, -50, -64,
    ],
    chess.BISHOP: [
       -14, -21, -11,  -8,  -7,  -9, -17, -24,
        -8,  -4,   7, -12,  -3, -13,  -4, -14,
         2,  -8,   0,  -1,  -2,   6,   0,   4,
        -3,   9,  12,   9,  14,  10,   3,   2,
        -6,   3,  13,  19,   7,  10,  -3,  -9,
       -12,  -3,   8,  10,  13,   3,  -7, -15,
       -14, -18,  -7,  -1,   4,  -9, -15, -27,
       -23,  -9, -23,  -5,  -9, -16,  -5, -17,
    ],
    chess.ROOK: [
        13,  10,  18,  15,  12,  12,   8,   5,
        11,  13,  13,  11,  -3,   3,   8,   3,
         7,   7,   7,   5,   4,  -3,  -5,  -3,
         4,   3,  13,   1,   2,   1,  -1,   2,
         3,   5,   8,   4,  -5,  -6,  -8, -11,
        -4,   0,  -5,  -1,  -7, -12,  -8, -16,
        -6,  -6,   0,   2,  -9,  -9, -11,  -3,
        -9,   2,   3,  -1,  -5, -13,   4, -20,
    ],
    chess.QUEEN: [
        -9,  22,  22,  27,  27,  19,  10,  20,
       -17,  20,  32,  41,  58,  25,  30,   0,
       -20,   6,   9,  49,  47,  35,  19,   9,
         3,  22,  24,  45,  57,  40,  57,  36,
       -18,  28,  19,  47,  31,  34,  39,  23,
       -16, -27,  15,   6,   9,  17,  10,   5,
       -22, -23, -30, -16, -16, -23, -36, -32,
       -33, -28, -22, -43,  -5, -32, -20, -41,
    ],
    chess.KING: [
       -74, -35, -18, -18, -11,  15,   4, -17,
       -12,  17,  14,  17,  17,  38,  23,  11,
        10,  17,  23,  15,  20,  45,  44,  13,
        -8,  22,  24,  27,  26,  33,  26,   3,
       -18,  -4,  21,  24,  27,  23,   9, -11,
       -19,  -3,  11,  21,  23,  16,   7,  -9,
       -27, -11,   4,  13,  14,   4,  -5, -17,
       -53, -34, -21, -11, -28, -14, -24, -43,
    ],
}

# Precompute tables indexed directly by python-chess square (a1=0 .. h8=63)
MG_TABLE = {chess.WHITE: {}, chess.BLACK: {}}
EG_TABLE = {chess.WHITE: {}, chess.BLACK: {}}

for pt in chess.PIECE_TYPES:
    mg_w = [0] * 64
    eg_w = [0] * 64
    mg_b = [0] * 64
    eg_b = [0] * 64
    for sq in range(64):
        # python-chess square 0 is a1; raw tables have a8 at index 0
        w_idx = chess.square_mirror(sq)
        b_idx = sq
        mg_w[sq] = MG_VALUE[pt] + _MG_PST_RAW[pt][w_idx]
        eg_w[sq] = EG_VALUE[pt] + _EG_PST_RAW[pt][w_idx]
        mg_b[sq] = MG_VALUE[pt] + _MG_PST_RAW[pt][b_idx]
        eg_b[sq] = EG_VALUE[pt] + _EG_PST_RAW[pt][b_idx]
    MG_TABLE[chess.WHITE][pt] = tuple(mg_w)
    EG_TABLE[chess.WHITE][pt] = tuple(eg_w)
    MG_TABLE[chess.BLACK][pt] = tuple(mg_b)
    EG_TABLE[chess.BLACK][pt] = tuple(eg_b)

MVV_LVA_VALUES = (0, 100, 320, 330, 500, 900, 20000)



# Fast Static Evaluation (side-to-move perspective)
def evaluate(board: chess.Board) -> int:
    mg_w = mg_b = eg_w = eg_b = 0
    phase = 0

    for pt in chess.PIECE_TYPES:
        pw = PHASE_WEIGHT[pt]
        w_bb = board.pieces_mask(pt, chess.WHITE)
        b_bb = board.pieces_mask(pt, chess.BLACK)

        mg_wt = MG_TABLE[chess.WHITE][pt]
        eg_wt = EG_TABLE[chess.WHITE][pt]
        while w_bb:
            lsb = w_bb & -w_bb
            sq = lsb.bit_length() - 1
            mg_w += mg_wt[sq]
            eg_w += eg_wt[sq]
            phase += pw
            w_bb ^= lsb

        mg_bt = MG_TABLE[chess.BLACK][pt]
        eg_bt = EG_TABLE[chess.BLACK][pt]
        while b_bb:
            lsb = b_bb & -b_bb
            sq = lsb.bit_length() - 1
            mg_b += mg_bt[sq]
            eg_b += eg_bt[sq]
            phase += pw
            b_bb ^= lsb

    # Bishop pair bonus
    if chess.popcount(board.pieces_mask(chess.BISHOP, chess.WHITE)) >= 2:
        mg_w += 30
        eg_w += 50
    if chess.popcount(board.pieces_mask(chess.BISHOP, chess.BLACK)) >= 2:
        mg_b += 30
        eg_b += 50

    if phase > MAX_PHASE:
        phase = MAX_PHASE

    mg_score = mg_w - mg_b
    eg_score = eg_w - eg_b
    score = (mg_score * phase + eg_score * (MAX_PHASE - phase)) // MAX_PHASE
    return score if board.turn == chess.WHITE else -score


# Search Engine (No Position-Keyed Tables)
class SearchTimeout(Exception):
    pass


class ChessSearcher:
    def __init__(self, deadline: float):
        self.deadline = deadline
        self.nodes = 0
        self.killers = [[None, None] for _ in range(MAX_DEPTH + 10)]
        self.history = [[0] * 64 for _ in range(64)]

    def _check_time(self):
        self.nodes += 1
        if (self.nodes & (CHECK_INTERVAL - 1)) == 0:
            if time.perf_counter() >= self.deadline:
                raise SearchTimeout()

    def _score_move(self, board: chess.Board, move: chess.Move, ply: int, pv_move: chess.Move | None) -> int:
        if pv_move is not None and move == pv_move:
            return 2_000_000

        if board.is_capture(move):
            victim = board.piece_type_at(move.to_square)
            if victim is None:  # en passant
                victim = chess.PAWN
            attacker = board.piece_type_at(move.from_square) or chess.PAWN
            return 1_000_000 + MVV_LVA_VALUES[victim] * 10 - MVV_LVA_VALUES[attacker]

        if move.promotion:
            return 900_000 + MVV_LVA_VALUES[move.promotion]

        k0, k1 = self.killers[ply]
        if move == k0:
            return 800_000
        if move == k1:
            return 790_000

        return self.history[move.from_square][move.to_square]

    def _quiescence(self, board: chess.Board, alpha: int, beta: int, qply: int) -> int:
        self._check_time()

        stand_pat = evaluate(board)
        if stand_pat >= beta:
            return beta
        if stand_pat > alpha:
            alpha = stand_pat

        if qply >= 8:
            return alpha

        # Generate captures and promotions only
        tactical_moves = []
        for move in board.legal_moves:
            if board.is_capture(move) or move.promotion:
                victim = board.piece_type_at(move.to_square)
                if victim is None and board.is_capture(move):
                    victim = chess.PAWN
                attacker = board.piece_type_at(move.from_square) or chess.PAWN
                promo_val = MVV_LVA_VALUES[move.promotion] if move.promotion else 0
                score = (MVV_LVA_VALUES[victim] if victim else 0) * 10 - MVV_LVA_VALUES[attacker] + promo_val
                tactical_moves.append((score, move))

        tactical_moves.sort(key=lambda x: x[0], reverse=True)

        for _, move in tactical_moves:
            # Delta pruning
            if not move.promotion:
                victim = board.piece_type_at(move.to_square) or chess.PAWN
                if stand_pat + MVV_LVA_VALUES[victim] + 200 < alpha:
                    continue

            board.push(move)
            score = -self._quiescence(board, -beta, -alpha, qply + 1)
            board.pop()

            if score >= beta:
                return beta
            if score > alpha:
                alpha = score

        return alpha

    def _negamax(self, board: chess.Board, depth: int, alpha: int, beta: int, ply: int, allow_null: bool) -> int:
        self._check_time()

        if ply > 0 and (board.is_fifty_moves() or board.is_insufficient_material() or board.is_repetition(2)):
            return 0

        in_check = board.is_check()
        if in_check:
            depth += 1  # Check extension

        if depth <= 0:
            return self._quiescence(board, alpha, beta, 0)

        # Null-Move Pruning
        if allow_null and not in_check and depth >= 3 and ply > 0:
            # Ensure side to move has non-pawn material to avoid zugzwang
            us = board.turn
            has_pieces = (
                board.pieces_mask(chess.KNIGHT, us)
                | board.pieces_mask(chess.BISHOP, us)
                | board.pieces_mask(chess.ROOK, us)
                | board.pieces_mask(chess.QUEEN, us)
            )
            if has_pieces:
                board.push(chess.Move.null())
                score = -self._negamax(board, depth - 3, -beta, -beta + 1, ply + 1, False)
                board.pop()
                if score >= beta:
                    return beta

        moves = list(board.legal_moves)
        if not moves:
            return -MATE_SCORE + ply if in_check else 0

        moves.sort(key=lambda m: self._score_move(board, m, ply, None), reverse=True)

        best_score = -INF
        for idx, move in enumerate(moves):
            is_quiet = not board.is_capture(move) and not move.promotion
            board.push(move)

            # Late Move Reductions (LMR) for quiet late moves
            if idx >= 4 and depth >= 3 and is_quiet and not in_check and not board.is_check():
                score = -self._negamax(board, depth - 2, -alpha - 1, -alpha, ply + 1, True)
                if score > alpha:
                    score = -self._negamax(board, depth - 1, -beta, -alpha, ply + 1, True)
            else:
                score = -self._negamax(board, depth - 1, -beta, -alpha, ply + 1, True)

            board.pop()

            if score > best_score:
                best_score = score
            if score > alpha:
                alpha = score
            if alpha >= beta:
                if is_quiet:
                    if self.killers[ply][0] != move:
                        self.killers[ply][1] = self.killers[ply][0]
                        self.killers[ply][0] = move
                    self.history[move.from_square][move.to_square] += depth * depth
                break

        return best_score

    def search(self, board: chess.Board) -> chess.Move:
        legal_moves = list(board.legal_moves)
        if len(legal_moves) == 1:
            return legal_moves[0]

        best_move = legal_moves[0]

        for depth in range(1, MAX_DEPTH + 1):
            try:
                alpha = -INF
                beta = INF
                current_best = best_move
                best_score = -INF

                ordered = sorted(
                    legal_moves,
                    key=lambda m: self._score_move(board, m, 0, best_move),
                    reverse=True,
                )

                for move in ordered:
                    board.push(move)
                    score = -self._negamax(board, depth - 1, -beta, -alpha, 1, True)
                    board.pop()

                    if score > best_score:
                        best_score = score
                        current_best = move
                    if score > alpha:
                        alpha = score

                best_move = current_best

                # Stop early if forced mate is found
                if best_score >= MATE_SCORE - 100:
                    break

            except SearchTimeout:
                break

        return best_move

def get_move(fen: str) -> str:
    board = chess.Board(fen)
    legal_moves = list(board.legal_moves)
    if not legal_moves:
        return ""

    fallback = legal_moves[0].uci()
    try:
        deadline = time.perf_counter() + TIME_LIMIT
        searcher = ChessSearcher(deadline)
        best_move = searcher.search(board)
        if best_move in board.legal_moves:
            return best_move.uci()
        return fallback
    except Exception as e:
        print("ERROR:", repr(e))
        return fallback


#debug code
#fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
#t0 = time.perf_counter()
#move = get_move(fen)
#print(f"Move: {move}, Time: {time.perf_counter() - t0:.3f}s")