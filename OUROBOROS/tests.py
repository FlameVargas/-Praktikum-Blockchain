# tests.py
from chain import merkle_root, Block, BlockHeader, mine_block, validate_chain, merkle_proof, verify_proof, sha256_hex
import time, json, sys

# Data contoh
T1 = {"from":"Alice","to":"Bob","amt":10}
T2 = {"from":"Bob","to":"Carol","amt":5}
T3 = {"from":"Carol","to":"Dave","amt":2}
T4 = {"from":"Dave","to":"Alice","amt":1}
TXS = [T1,T2,T3,T4]

# Hash expected
exp = {
    "ROOT":"8a2c3f0894c50aa4875ee9fc8bb5d20155caf42e698a4d6f91e2fe1eb25a2eae"
}


def test_merkle_root_matches_expected():
    root = merkle_root(TXS)
    assert root == exp["ROOT"], f"Merkle root mismatch: {root} != {exp['ROOT']}"

def test_pow_and_chain_validation():
    genesis = Block(BlockHeader(0, time.time(), "0"*64, "0"*64, 0, 3), [])
    blk = mine_block(genesis, TXS, difficulty=3)
    assert validate_chain([genesis, blk]), "Chain should be valid"

def test_merkle_proof_T3():
    root = merkle_root(TXS)
    proof = merkle_proof(TXS, index=2)
    assert verify_proof(T3, proof, root), "Proof(T3) should verify to ROOT"

if __name__ == "__main__":
    try:
        test_merkle_root_matches_expected()
        test_pow_and_chain_validation()
        test_merkle_proof_T3()
        print("All checks passed.")
    except AssertionError as e:
        print("TEST FAIL:", e); sys.exit(1)
