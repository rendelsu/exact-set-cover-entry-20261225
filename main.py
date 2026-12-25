import os
import sys

sys.setrecursionlimit(10000)


def solve_one(universe_size, raw_masks):
    full = (1 << universe_size) - 1
    masks = list({m for m in raw_masks if m})
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    # Drop every subset that another subset contains; it can never help
    # a smallest cover more than the larger one does.
    masks.sort(key=int.bit_count, reverse=True)
    kept = []
    for m in masks:
        dominated = False
        for k in kept:
            if m & ~k == 0:
                dominated = True
                break
        if not dominated:
            kept.append(m)
    masks = kept
    count = len(masks)

    cover = [[] for _ in range(universe_size)]
    covmask = [0] * universe_size
    expanded = [0] * universe_size
    for j, m in enumerate(masks):
        bit = 1 << (8 * j)
        rest = m
        while rest:
            low = rest & -rest
            e = low.bit_length() - 1
            cover[e].append(j)
            covmask[e] |= 1 << j
            expanded[e] |= bit
            rest ^= low

    # An element held by exactly one available subset forces that subset
    # into every cover; take it and repeat on what remains.
    offset = 0
    taken = 0
    active = list(range(universe_size))
    changed = True
    while changed:
        changed = False
        for e in active:
            avail = covmask[e] & ~taken
            if avail and avail & (avail - 1) == 0:
                j = avail.bit_length() - 1
                taken |= 1 << j
                offset += 1
                chosen = masks[j]
                active = [x for x in active if not (chosen >> x) & 1]
                changed = True
                break
    if not active:
        return offset
    remaining = 0
    for e in active:
        remaining |= 1 << e
    active_count = len(active)

    # Lower bound: even the largest subsets, overlap ignored, must hold
    # every remaining element between them.
    prefix = [0]
    for m in masks:
        prefix.append(prefix[-1] + m.bit_count())
    lower = 1
    while prefix[lower] < active_count:
        lower += 1

    # Upper bound: the plain greedy cover.
    uncovered = remaining
    upper = 0
    while uncovered:
        best_gain = -1
        best_mask = 0
        for m in masks:
            gain = (m & uncovered).bit_count()
            if gain > best_gain:
                best_gain = gain
                best_mask = m
        uncovered &= ~best_mask
        upper += 1
    if lower >= upper:
        return offset + upper

    for e in range(universe_size):
        cover[e].sort(key=lambda j: -masks[j].bit_count())
    failed = {}
    expanded_get = expanded.__getitem__

    # Decision search: is there a cover with r subsets?  Branch on the
    # uncovered element held by the fewest available subsets.  Trying a
    # candidate bans the candidates tried before it, so no combination
    # of subsets is ever explored twice in a different order.
    def search(uncovered, elements, r, banned, left):
        if not uncovered:
            return True
        if r == 0 or prefix[r] < left:
            return False
        # Gain of every subset against what is left, packed one byte per
        # subset into a single integer sum over the left elements.
        gains = sum(map(expanded_get, elements)).to_bytes(count, "little")
        # Sum of the r largest gains (and the r-th largest) by counting;
        # gains are small, so this beats sorting.
        need = r
        top_sum = 0
        rth = 0
        for value in range(max(gains), -1, -1):
            seen = gains.count(value)
            if seen >= need:
                top_sum += value * need
                rth = value
                break
            top_sum += value * seen
            need -= seen
        if top_sum < left:
            return False
        key = uncovered + (banned << 40)
        known = failed.get(key)
        if known is not None and known >= r:
            return False
        best_element = -1
        best_count = 999
        allowed = ~banned
        for e in elements:
            holders = (covmask[e] & allowed).bit_count()
            if holders < best_count:
                best_count = holders
                best_element = e
                if holders <= 2:
                    break
        if best_count == 0:
            return False
        # A candidate whose gain, plus the best r-1 other gains, cannot
        # reach the elements left can be skipped outright.
        candidates = [
            j
            for j in cover[best_element]
            if not (banned >> j) & 1
            and gains[j] + top_sum - max(gains[j], rth) >= left
        ]
        if not candidates:
            return False
        if len(candidates) > 1:
            effective = [masks[j] & uncovered for j in candidates]
            keep = []
            for i, j in enumerate(candidates):
                mine = effective[i]
                dominated = False
                for t in range(len(candidates)):
                    other = effective[t]
                    if mine | other == other and (mine != other or t < i):
                        dominated = True
                        break
                if not dominated:
                    keep.append(j)
            keep.sort(key=gains.__getitem__, reverse=True)
            candidates = keep
        ban = banned
        for j in candidates:
            chosen = masks[j]
            child = [e for e in elements if not (chosen >> e) & 1]
            if search(uncovered & ~chosen, child, r - 1, ban, len(child)):
                return True
            ban |= 1 << j
        if failed.get(key, -1) < r:
            failed[key] = r
        return False

    for k in range(lower, upper):
        if search(remaining, active, k, taken, active_count):
            return offset + k
    return offset + upper


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(input_dir)[0]
    with open(os.path.join(input_dir, name), "rb") as handle:
        numbers = list(map(int, handle.read().split()))
    answers = []
    pos = 1
    bits = [1 << e for e in range(40)]
    for _ in range(numbers[0]):
        universe_size = numbers[pos]
        subset_count = numbers[pos + 1]
        pos += 2
        masks = []
        for _ in range(subset_count):
            size = numbers[pos]
            pos += 1
            mask = 0
            for e in numbers[pos:pos + size]:
                mask |= bits[e]
            pos += size
            masks.append(mask)
        answers.append(str(solve_one(universe_size, masks)))
    os.umask(0o022)
    os.makedirs(output_dir, mode=0o755, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(output_dir, out_name), "w") as handle:
        handle.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
