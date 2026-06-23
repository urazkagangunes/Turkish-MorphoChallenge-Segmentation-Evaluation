# make_bpe_sbpe_mc.py
# BPE / S-BPE prediction üretir ve borrowed varyantlarını çıkarır.

from pathlib import Path
import os
import re
import math
import unicodedata
from collections import defaultdict

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent

MC_DIR = BASE_DIR
TSEG_DIR = PROJECT_DIR / "TurkishMorphologySegmentation-main"

SURFACES_PATH = MC_DIR / "mc_gold_surfaces.txt"
LOAN_PATH = TSEG_DIR / "data" / "data" / "Turkish" / "tr_loanwords.txt"

NMT_TRAIN_DIR = MC_DIR / "nmt_train"
TRAIN_TR = NMT_TRAIN_DIR / "train.tr"
TRAIN_EN = NMT_TRAIN_DIR / "train.en"
COMBINED_TRAIN = NMT_TRAIN_DIR / "train.tr_en_combined.txt"

BPE_CODES = MC_DIR / "bpe_tren.codes"
SBPE_CODES = MC_DIR / "sbpe_tren.codes"

BPE_OUT = MC_DIR / "bpe_tren_mc.segmentation.tur"
SBPE_OUT = MC_DIR / "sbpe_tren_mc.segmentation.tur"

BPE_BORROWED_OUT = MC_DIR / "bpe_tren_mc.borrowed.segmentation.tur"
SBPE_BORROWED_OUT = MC_DIR / "sbpe_tren_mc.borrowed.segmentation.tur"

EOW = "</w>"


class CachedScoreValue:
    def __init__(self, value, score, timestamp):
        self.value = value
        self.score = score
        self.timestamp = timestamp


class HeapWithInverseIndex:
    def __init__(self, ini_vector=None, compare_function=lambda a, b: a > b,
                 value_score_function=lambda x: x, key_function=lambda x: x,
                 use_score_caching=False):
        self.cmp = lambda a, b: compare_function(self._get_value_score(a), self._get_value_score(b))
        self.timestep = 0
        self.use_score_caching = use_score_caching
        self.value_score_function = value_score_function
        self.inverse_index = {}
        self.keyf = lambda v: key_function(v.value)
        self.invalid_pos = set()
        self.data = []

        if ini_vector:
            for i, x in enumerate(ini_vector):
                value = CachedScoreValue(x, None, None)
                self.data.append(value)
                self.inverse_index[self.keyf(value)] = i
            self.heapify()

    def _get_value_score(self, cached_score_data):
        if not self.use_score_caching:
            return self.value_score_function(cached_score_data.value)
        if cached_score_data.timestamp != self.timestep:
            cached_score_data.score = self.value_score_function(cached_score_data.value)
            cached_score_data.timestamp = self.timestep
        return cached_score_data.score

    def increase_timestep(self):
        self.timestep += 1

    def __len__(self):
        return len(self.data)

    def _swap_pos(self, i, j):
        ori_i_is_invalid = i in self.invalid_pos
        ori_j_is_invalid = j in self.invalid_pos
        self.data[i], self.data[j] = self.data[j], self.data[i]

        if ori_i_is_invalid:
            self.invalid_pos.add(j)
        else:
            self.invalid_pos.discard(j)
            self.inverse_index[self.keyf(self.data[j])] = j

        if ori_j_is_invalid:
            self.invalid_pos.add(i)
        else:
            self.invalid_pos.discard(i)
            self.inverse_index[self.keyf(self.data[i])] = i

    def insert(self, elem):
        if self.invalid_pos:
            target_pos = self.invalid_pos.pop()
            new_elem = CachedScoreValue(elem, None, None)
            self.data[target_pos] = new_elem
            self.inverse_index[self.keyf(new_elem)] = target_pos
            self.sift_down(target_pos)
            self.sift_up(target_pos)
        else:
            new_elem = CachedScoreValue(elem, None, None)
            self.inverse_index[self.keyf(new_elem)] = len(self.data)
            self.data.append(new_elem)
            self.sift_up(len(self.data) - 1)

    def get(self, key):
        pos = self.inverse_index.get(key)
        return self.data[pos].value if pos is not None else None

    def pop_max_cached_value(self):
        if not self.data:
            raise IndexError("Heap is empty")
        if 0 in self.invalid_pos:
            self.push_invalid(0)
        if 0 in self.invalid_pos:
            raise IndexError("No valid elements in heap")

        maximum = self.data[0]
        del self.inverse_index[self.keyf(self.data[0])]

        if len(self.data) > 1:
            self.clean_invalid()
            last_element_pos = len(self.data) - 1
            if last_element_pos in self.invalid_pos:
                self.invalid_pos.add(0)
                self.invalid_pos.discard(last_element_pos)
            self.data[0] = self.data.pop()
            self.inverse_index[self.keyf(self.data[0])] = 0
            self.sift_down(0)
        else:
            self.data = []
            self.invalid_pos = set()
        return maximum

    def parent(self, i):
        return (i - 1) // 2

    def left_child(self, i):
        return 2 * i + 1

    def right_child(self, i):
        return 2 * i + 2

    def has_child(self, i):
        return self.left_child(i) < len(self.data)

    def heapify(self):
        start = self.parent(len(self.data) - 1)
        while start >= 0:
            self.sift_down(start)
            start -= 1

    def invalidate_key(self, key):
        pos = self.inverse_index.get(key)
        if pos is not None:
            self.invalid_pos.add(pos)
            del self.inverse_index[key]

    def push_invalid(self, pos):
        root = pos
        if pos not in self.invalid_pos:
            return
        if self.has_child(root):
            left = self.left_child(root)
            right = self.right_child(root)

            if left in self.invalid_pos:
                self.push_invalid(left)
            if right < len(self.data) and right in self.invalid_pos:
                self.push_invalid(right)

            if right < len(self.data):
                if right not in self.invalid_pos and left not in self.invalid_pos:
                    exchange_with = left if self.cmp(self.data[left], self.data[right]) else right
                elif left not in self.invalid_pos:
                    exchange_with = left
                else:
                    exchange_with = right
            else:
                exchange_with = left

            if exchange_with not in self.invalid_pos:
                self._swap_pos(root, exchange_with)
                self.push_invalid(exchange_with)
                self.clean_invalid()

    def clean_invalid(self):
        while self.data and (len(self.data) - 1) in self.invalid_pos:
            self.invalid_pos.discard(len(self.data) - 1)
            self.data.pop()

    def sift_down(self, pos):
        root = pos
        if root in self.invalid_pos:
            return
        while self.has_child(root):
            left = self.left_child(root)
            right = self.right_child(root)

            if left in self.invalid_pos:
                self.push_invalid(left)
            if right < len(self.data) and right in self.invalid_pos:
                self.push_invalid(right)

            if left in self.invalid_pos:
                if right >= len(self.data) or right in self.invalid_pos:
                    break
                child = right
            else:
                if right >= len(self.data) or right in self.invalid_pos:
                    child = left
                else:
                    child = left if self.cmp(self.data[left], self.data[right]) else right

            if self.cmp(self.data[child], self.data[root]):
                self._swap_pos(root, child)
                root = child
            else:
                break
        self.clean_invalid()

    def sift_up(self, pos):
        root = pos
        if root in self.invalid_pos:
            return
        while root > 0:
            parent = self.parent(root)
            if parent in self.invalid_pos:
                self._swap_pos(root, parent)
                self.sift_down(parent)
                root = parent
            elif self.cmp(self.data[root], self.data[parent]):
                self._swap_pos(root, parent)
                root = parent
            else:
                break
        self.clean_invalid()


class VocabCounter:
    def __init__(self, fp_ins, is_dict=False):
        self.forward_index = {}
        self.inverse_index = []
        self.counter = []

        for fp in fp_ins:
            for line in fp:
                fields = line.strip().split()
                if is_dict:
                    assert len(fields) == 2
                    self._add_word(fields[0], count=int(fields[1]))
                else:
                    for w in fields:
                        if w:
                            self._add_word(w)

    def _add_word(self, word, count=1):
        word_eow = tuple(word[:-1]) + (word[-1] + EOW,)
        index = self.forward_index.get(word_eow)
        if index is None:
            index = len(self.inverse_index)
            self.forward_index[word_eow] = index
            self.inverse_index.append(word_eow)
            self.counter.append(0)
        self.counter[index] += count

    def substitute(self, old_word, new_word):
        pos = self.forward_index[old_word]
        del self.forward_index[old_word]
        self.forward_index[new_word] = pos
        self.inverse_index[pos] = new_word

    def get_word(self, pos):
        return self.inverse_index[pos]

    def get_counts_from_index(self, pos):
        return self.counter[pos]

    def __iter__(self):
        for pos, word in enumerate(self.inverse_index):
            yield pos, word, self.counter[pos]


class PairStats:
    def __init__(self, vocab, probabilistic):
        self.vocab = vocab
        self.probabilistic = probabilistic

        raw_stats = defaultdict(int)
        self.vocab_entries_for_pair = defaultdict(set)

        for pos, word, freq in self.vocab:
            for pair, count in self.get_pair_stats_from_word(word).items():
                raw_stats[pair] += count * freq
                self.vocab_entries_for_pair[pair].add(pos)

        if self.probabilistic:
            self.produced_count = defaultdict(int)
            self.n_running_symbols = 0
            for _, word, freq in self.vocab:
                for unit in word:
                    self.produced_count[unit] += freq
                    self.n_running_symbols += freq

        self.stats_heap = HeapWithInverseIndex(
            value_score_function=self._get_scoring_function(),
            use_score_caching=True,
            key_function=lambda x: x[1]
        )

        for pair in [(freq, pair) for pair, freq in raw_stats.items()]:
            self.stats_heap.insert(pair)

    def get_pair_stats_from_word(self, word, filter_elems=None):
        pair_stats = defaultdict(int)
        idx = 1
        while idx < len(word):
            pair = (word[idx - 1], word[idx])
            if filter_elems is None or (pair[0] in filter_elems or pair[1] in filter_elems):
                pair_stats[pair] += 1

            if self.probabilistic and pair[0] == pair[1] and idx < len(word) - 1 and word[idx] == word[idx + 1]:
                idx += 2
            else:
                idx += 1
        return pair_stats

    def probabilistic_score_laplace(self, unit, new_unit_count):
        total_count = self.n_running_symbols
        normalization = total_count - new_unit_count
        first_count = self.produced_count[unit[0]] - new_unit_count
        second_count = self.produced_count[unit[1]] - new_unit_count

        return new_unit_count * (
            math.log(new_unit_count + 1)
            - math.log(first_count + 1)
            - math.log(second_count + 1)
            + math.log(normalization + len(self.produced_count) + 1)
        )

    def _get_scoring_function(self):
        if self.probabilistic:
            return lambda a: (self.probabilistic_score_laplace(a[1], a[0]), a[1])
        return lambda a: a

    def pop_max(self):
        heap_max = self.stats_heap.pop_max_cached_value()
        freq, pair = heap_max.value
        self.stats_heap.increase_timestep()

        first, second = pair
        pair_str = first + second

        if self.probabilistic:
            self.n_running_symbols -= freq
            self.produced_count[first] -= freq
            self.produced_count[second] -= freq
            self.produced_count[pair_str] += freq

        pair_str_safe = pair_str.replace("\\", "\\\\")
        pattern = re.compile(r"(?<!\S)" + re.escape(first + " " + second) + r"(?!\S)")

        stats_changes = {}

        for w_index in list(self.vocab_entries_for_pair[pair]):
            old_word = self.vocab.get_word(w_index)
            new_word = " ".join(old_word)
            new_word = pattern.sub(pair_str_safe, new_word)
            new_word = tuple(new_word.split(" "))
            self.vocab.substitute(old_word, new_word)

            freqs = self.vocab.get_counts_from_index(w_index)
            self._update_stats(pair, old_word, new_word, freqs, w_index, stats_changes)

        updated_stats = {}
        for mod_pair, freq_change in stats_changes.items():
            heap_entry = self.stats_heap.get(mod_pair)
            if not heap_entry:
                updated_stats[mod_pair] = freq_change
            else:
                updated_stats[mod_pair] = heap_entry[0] + freq_change
                self.stats_heap.invalidate_key(mod_pair)

        for mod_pair, freq2 in updated_stats.items():
            if freq2 > 0:
                self.stats_heap.insert((freq2, mod_pair))

        del self.vocab_entries_for_pair[pair]
        return (freq, pair), heap_max.score

    def _update_stats(self, new_pair, old_word, new_word, freq, w_index, stats_changes):
        filter_set = {new_pair[0], new_pair[1], new_pair[0] + new_pair[1]}
        old_stats = self.get_pair_stats_from_word(old_word, filter_set)
        new_stats = self.get_pair_stats_from_word(new_word, filter_set)

        for pair in sorted(set(old_stats) | set(new_stats)):
            if pair == new_pair:
                continue

            diff = new_stats.get(pair, 0) - old_stats.get(pair, 0)
            if diff != 0:
                stats_changes[pair] = stats_changes.get(pair, 0) + diff * freq
                if new_stats.get(pair, 0) > 0:
                    self.vocab_entries_for_pair[pair].add(w_index)


def learn_bpe(infiles, outfile, num_symbols_ori, probabilistic=False,
              frac_stopping=None, frac_stopping_average_n=100,
              min_frequency=2, is_dict=False, total_symbols=False,
              verbose=False):
    outfile.write("#version: 0.2\n")
    vocab = VocabCounter(infiles, is_dict)
    pair_stats = PairStats(vocab, probabilistic)

    ini_score = None
    frac_stopping_accum = 0.0
    num_written = 0

    for num_written in range(num_symbols_ori):
        try:
            (freq, pair), score = pair_stats.pop_max()
        except IndexError:
            print(f"No more pairs after {num_written} merges. Stopping.")
            break

        if probabilistic and frac_stopping is not None and frac_stopping > 0.0:
            frac_stopping_accum += score[0]

            if num_written + 1 == frac_stopping_average_n:
                ini_score = frac_stopping_accum / frac_stopping_average_n
                frac_stopping_accum = 0.0

            elif (num_written + 1) % frac_stopping_average_n == 0:
                avg = frac_stopping_accum / frac_stopping_average_n

                if ini_score is not None and avg < frac_stopping * ini_score:
                    print(
                        f"Stopping due to frac-stopping after {num_written} merges "
                        f"({avg} < {frac_stopping} * {ini_score})"
                    )
                    break

                frac_stopping_accum = 0.0

        if (not probabilistic) and freq < min_frequency:
            print(f"No pair has frequency >= {min_frequency}. Stopping after {num_written} merges.")
            break

        outfile.write(f"{pair[0]} {pair[1]}\n")

    print(f"{num_written} pairs written.")
    return num_written


def load_bpe_codes(path):
    merges = []
    with open(path, encoding="utf8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            a, b = line.split()
            merges.append((a, b))
    return {pair: i for i, pair in enumerate(merges)}


def bpe_segment_word(word, merge_rank):
    if not word:
        return []

    symbols = list(word[:-1]) + [word[-1] + EOW]
    pairs = {(symbols[i], symbols[i + 1]) for i in range(len(symbols) - 1)}

    while True:
        candidates = [(merge_rank[p], p) for p in pairs if p in merge_rank]
        if not candidates:
            break

        _, best = min(candidates)
        first, second = best

        new_symbols = []
        i = 0
        while i < len(symbols):
            if i < len(symbols) - 1 and symbols[i] == first and symbols[i + 1] == second:
                new_symbols.append(first + second)
                i += 2
            else:
                new_symbols.append(symbols[i])
                i += 1

        symbols = new_symbols

        if len(symbols) == 1:
            break

        pairs = {(symbols[i], symbols[i + 1]) for i in range(len(symbols) - 1)}

    if symbols and symbols[-1].endswith(EOW):
        symbols[-1] = symbols[-1][:-len(EOW)]

    return symbols


def norm(s):
    return unicodedata.normalize("NFKC", s).lower().strip()


def load_loanwords(path):
    loan = set()
    with open(path, encoding="utf8", errors="ignore") as f:
        for line in f:
            w = line.strip()
            if w:
                loan.add(norm(w))
    return loan


def write_segmentations(words, rank, out_path):
    with open(out_path, "w", encoding="utf8") as out:
        for w in words:
            seg = " ".join(bpe_segment_word(w, rank))
            if not seg:
                seg = w
            out.write(f"{w}\t{seg}\n")


def apply_borrowed(seg_in, seg_out, loanwords):
    changed = 0
    total = 0

    with open(seg_in, encoding="utf8") as fin, open(seg_out, "w", encoding="utf8") as fout:
        for line in fin:
            line = line.rstrip("\n")
            if not line:
                continue

            total += 1
            w, seg = line.split("\t", 1)

            if norm(w) in loanwords:
                fout.write(f"{w}\t{w}\n")
                changed += 1
            else:
                fout.write(line + "\n")

    print(f"{os.path.basename(seg_out)}: borrowed changed {changed}/{total}")


def build_combined_train():
    if not TRAIN_TR.exists():
        raise FileNotFoundError(f"Missing file: {TRAIN_TR}")

    if not TRAIN_EN.exists():
        raise FileNotFoundError(f"Missing file: {TRAIN_EN}")

    with open(TRAIN_TR, encoding="utf8", errors="ignore") as f_tr, \
         open(TRAIN_EN, encoding="utf8", errors="ignore") as f_en, \
         open(COMBINED_TRAIN, "w", encoding="utf8") as fout:

        for line in f_tr:
            line = line.strip()
            if line:
                fout.write(line + "\n")

        for line in f_en:
            line = line.strip()
            if line:
                fout.write(line + "\n")

    print("Combined NMT train corpus created:", COMBINED_TRAIN)


def main():
    with open(SURFACES_PATH, encoding="utf8", errors="ignore") as f:
        words = [line.strip() for line in f if line.strip()]

    print("MC word count:", len(words))

    build_combined_train()

    print("Learning BPE codes from NMT TR+EN training corpus...")
    with open(COMBINED_TRAIN, encoding="utf8", errors="ignore") as fin, \
         open(BPE_CODES, "w", encoding="utf8") as fout:
        learn_bpe(
            infiles=[fin],
            outfile=fout,
            num_symbols_ori=8000,
            probabilistic=False,
            frac_stopping=None,
            min_frequency=2,
            is_dict=False,
            total_symbols=False,
            verbose=False,
        )

    print("Learning S-BPE codes from NMT TR+EN training corpus...")
    with open(COMBINED_TRAIN, encoding="utf8", errors="ignore") as fin, \
         open(SBPE_CODES, "w", encoding="utf8") as fout:
        learn_bpe(
            infiles=[fin],
            outfile=fout,
            num_symbols_ori=8000,
            probabilistic=True,
            frac_stopping=0.002,
            frac_stopping_average_n=5,
            min_frequency=2,
            is_dict=False,
            total_symbols=False,
            verbose=False,
        )

    print("Loading BPE/S-BPE codes...")
    bpe_rank = load_bpe_codes(BPE_CODES)
    sbpe_rank = load_bpe_codes(SBPE_CODES)

    print("Applying BPE/S-BPE codes to Morpho Challenge word list...")
    write_segmentations(words, bpe_rank, BPE_OUT)
    write_segmentations(words, sbpe_rank, SBPE_OUT)

    loanwords = load_loanwords(LOAN_PATH)

    apply_borrowed(BPE_OUT, BPE_BORROWED_OUT, loanwords)
    apply_borrowed(SBPE_OUT, SBPE_BORROWED_OUT, loanwords)

    print("DONE")
    print("BPE codes:", BPE_CODES)
    print("S-BPE codes:", SBPE_CODES)
    print("BPE MC segmentation:", BPE_OUT)
    print("S-BPE MC segmentation:", SBPE_OUT)


if __name__ == "__main__":
    main()