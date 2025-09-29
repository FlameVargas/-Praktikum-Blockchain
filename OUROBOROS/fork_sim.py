# fork_sim.py
from dataclasses import dataclass
from typing import Dict, List, Optional
import time
from chain import Block, BlockHeader, mine_block, validate_block

def count_leading_hex_zero_nibbles(hexhash: str) -> int:
    n = 0
    for ch in hexhash:
        if ch == "0": n += 1
        else: break
    return n

def block_hash(b: Block) -> str:
    return b.header.hash()

def approx_block_work(b: Block) -> int:
    return 16 ** count_leading_hex_zero_nibbles(block_hash(b))

@dataclass
class Node:
    blk: Block
    parent: Optional[str]
    work: int
    cum_work: int

class ForkSim:
    def __init__(self, difficulty: int):
        self.genesis = Block(BlockHeader(0, time.time(), "0"*64, "0"*64, 0, difficulty), [])
        ghash = block_hash(self.genesis)
        gnode = Node(self.genesis, None, approx_block_work(self.genesis), approx_block_work(self.genesis))
        self.nodes: Dict[str, Node] = { ghash: gnode }
        self.best_tip = ghash
        self.difficulty = difficulty

    def add_child(self, parent_hash: str, txs: List[dict]) -> str:
        parent = self.nodes[parent_hash].blk
        child = mine_block(parent, txs, difficulty=self.difficulty)
        assert validate_block(parent, child), "invalid child mined"
        chash = block_hash(child)
        work = approx_block_work(child)
        cum = self.nodes[parent_hash].cum_work + work
        self.nodes[chash] = Node(child, parent_hash, work, cum)
        if (cum > self.nodes[self.best_tip].cum_work) or \
           (cum == self.nodes[self.best_tip].cum_work and chash < self.best_tip):
            self.best_tip = chash
        return chash

    def path_to_genesis(self, tip_hash: str) -> List[str]:
        path = []
        h = tip_hash
        while h:
            path.append(h)
            h = self.nodes[h].parent if h in self.nodes else None
        return list(reversed(path))

    def best_chain(self) -> List[str]:
        return self.path_to_genesis(self.best_tip)

def sample_txs(tag: str):
    return [
        {"from":"Alice","to":"Bob","amt":10,"tag":tag},
        {"from":"Bob","to":"Carol","amt":5,"tag":tag},
        {"from":"Carol","to":"Dave","amt":2,"tag":tag},
        {"from":"Dave","to":"Alice","amt":1,"tag":tag},
    ]

if __name__ == "__main__":
    sim = ForkSim(difficulty=3)
    g = sim.path_to_genesis(sim.best_tip)[0]
    print("Genesis:", g[:12], "...")

    a1 = sim.add_child(g, sample_txs("A1"))
    b1 = sim.add_child(g, sample_txs("B1"))
    print("\nSetelah 2 cabang dari genesis:")
    print(" Tip A1:", a1[:12], "cum:", sim.nodes[a1].cum_work)
    print(" Tip B1:", b1[:12], "cum:", sim.nodes[b1].cum_work)
    print(" Best tip:", sim.best_tip[:12])

    b2 = sim.add_child(b1, sample_txs("B2"))
    print("\nSetelah B menambah 1 blok lagi (B2):")
    print(" Tip B2:", b2[:12], "cum:", sim.nodes[b2].cum_work)
    print(" Best tip:", sim.best_tip[:12], "(REORG terjadi bila best tip pindah ke B2)")
