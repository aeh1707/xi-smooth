"""ARPA format language model I/O and querying."""

import sys
from typing import Dict, List, Tuple, Optional, TextIO

# Constants
GRAMS_MARKER = "-grams:"
END_MARKER = "\\end\\"
WORD_SEP = " "
BOS = "<s>"
EOS = "</s>"
UNK = "<unk>"
LOG_ZERO = -100


def print_err(*args, **kwargs):
    """Print to stderr."""
    print(*args, **kwargs, file=sys.stderr)


def load_lm(fname: str, max_ord: Optional[int] = None) -> Dict[int, Dict[str, Tuple[float, ...]]]:
    """
    Load an ARPA format language model.
    
    Args:
        fname: Path to ARPA file or '-' for stdin
        max_ord: Maximum n-gram order to load (default: load all)
        
    Returns:
        Dictionary mapping order to {ngram: (log_prob, backoff_weight)}
    """
    from ..utils.helpers import open_infile
    
    f = open_infile(fname)
    od = {}
    
    if max_ord is not None:
        orders = set(range(1, max_ord + 1))
    else:
        orders = set()
    
    print_err("Loading...")
    
    line = f.readline()
    while line:
        if END_MARKER in line:
            break
        elif GRAMS_MARKER in line:
            curord = int(line.split("\\", 1)[1].strip().replace(GRAMS_MARKER, ""))
            if max_ord is None or curord in orders:
                od[curord] = {}
                orders.discard(curord)
                
                for line in f:
                    line = line.strip()
                    if line:
                        if line.startswith("\\"):
                            break
                        parts = line.split("\t")
                        
                        if len(parts) >= 3:
                            # prob word backoff
                            od[curord][parts[1]] = (float(parts[0]), float(parts[2]))
                        elif len(parts) == 2:
                            # prob word (no backoff)
                            od[curord][parts[1]] = (float(parts[0]), )
                        else:
                            print_err(f"Warning: Invalid line format: {line}")
                            continue
        else:
            line = f.readline()
    
    if orders:
        print_err("Could not load orders:", orders)
    
    if UNK not in od[1]:
        print_err("*The ARPA file is missing <unk>. Substituting log10 probability -100.")
        od[1][UNK] = (LOG_ZERO, )
    
    return od


def get_bow(ng: str, od: Dict[str, Tuple[float, ...]], order: int) -> float:
    """
    Get backoff weight for an n-gram.
    
    Args:
        ng: N-gram string
        od: N-gram dictionary for specific order
        order: N-gram order
        
    Returns:
        Backoff weight (0.0 if not found)
    """
    try:
        return od[ng][1]
    except (IndexError, KeyError):
        return 0.0


def query_prob(ng_toks: List[str], 
               lm: Dict[int, Dict[str, Tuple[float, ...]]],
               ord: Optional[int] = None,
               backoff: Optional[float] = None) -> float:
    """
    Query probability of an n-gram with backoff.
    
    Args:
        ng_toks: List of tokens making up the n-gram
        lm: Loaded language model dictionary
        ord: N-gram order (default: len(ng_toks))
        backoff: Accumulated backoff weight
        
    Returns:
        Log10 probability
    """
    if ord is None:
        ord = len(ng_toks)
    
    ng = WORD_SEP.join(ng_toks)
    
    if ng in lm[ord]:
        p = lm[ord][ng][0]
        if backoff is not None:
            return p + backoff
        return p
    elif (not ng) or ord == 1:
        return -99
    
    # Backoff to lower order
    cr = ng_toks[1:]
    lc = WORD_SEP.join(ng_toks[:-1])
    
    if not lc or not cr:
        return -99
    
    try:
        if backoff is None:
            return query_prob(cr, lm, ord - 1, backoff=get_bow(lc, lm[ord - 1], ord - 1))
        else:
            return backoff + query_prob(cr, lm, ord - 1, 
                                       backoff=get_bow(lc, lm[ord - 1], ord - 1))
    except KeyError:
        print_err(f"ngram '{ng}' has '{lc}' as prefix. BOW expected but not found")
        raise


def get_sent_prob(sent: str, 
                  lm: Dict[int, Dict[str, Tuple[float, ...]]],
                  order: Optional[int] = None,
                  ignore_OOV: bool = False) -> Tuple[int, float]:
    """
    Compute sentence log probability.
    
    Args:
        sent: Input sentence string
        lm: Loaded language model
        order: Maximum n-gram order to use (default: use model's max order)
        ignore_OOV: If True, skip OOV words; if False, map to <unk>
        
    Returns:
        Tuple of (num_tokens, log_probability)
    """
    if ignore_OOV:
        tokens = [BOS] + [w for w in sent.split() if w in lm[1]] + [EOS]
    else:
        tokens = [BOS] + [w if w in lm[1] else UNK for w in sent.split()] + [EOS]
    
    l = len(tokens)
    max_ord = max(lm.keys())
    if order is not None:
        max_ord = min(max_ord, order)
    
    # Sum probabilities
    total = sum(query_prob(tokens[:i], lm) for i in range(2, min(max_ord, l)))
    total += sum(query_prob(tokens[i - max_ord:i], lm) 
                 for i in range(max_ord, l + 1))
    
    return l, total


def compute_perplexity(text_file: str,
                      lm: Dict[int, Dict[str, Tuple[float, ...]]],
                      order: Optional[int] = None,
                      ignore_OOV: bool = False) -> Tuple[float, float]:
    """
    Compute perplexity on a text file.
    
    Args:
        text_file: Path to text file or '-' for stdin
        lm: Loaded language model
        order: Maximum n-gram order
        ignore_OOV: Whether to ignore OOV words
        
    Returns:
        Tuple of (total_log_prob, perplexity)
    """
    from ..utils.helpers import open_infile
    
    f = open_infile(text_file)
    total_lprob = 0.0
    total_tokens = 0
    
    for line in f:
        line = line.strip()
        if line:
            ntokens, lprob = get_sent_prob(line, lm, order, ignore_OOV)
            total_lprob += lprob
            total_tokens += ntokens
    
    if total_tokens == 0:
        return 0.0, float('inf')
    
    total_ppl = 10 ** (-(total_lprob / total_tokens))
    return total_lprob, total_ppl
