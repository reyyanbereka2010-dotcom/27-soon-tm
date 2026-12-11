import unittest
import struct

from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs

from tools.kernel_diff import build, normalize


class KernelDiffTests(unittest.TestCase):
    def decode(self, assembly):
        decoder = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
        decoder.detail = True
        code = struct.pack("<" + "I" * len(assembly), *assembly)
        return list(decoder.disasm(code, 0x1000))

    def test_every_instruction_contributes_token(self):
        instructions = self.decode([0x90000000, 0x10000001, 0x91002000, 0xd1001021, 0x54000000, 0x94000000])
        tokens, hashes, mnemonic_hashes = normalize(instructions)
        self.assertEqual(len(instructions), len(tokens))
        self.assertEqual(len(tokens), len(hashes))
        self.assertEqual(len(tokens), len(mnemonic_hashes))
        for mnemonic in ("adrp", "adr", "add", "sub", "b.eq", "bl"):
            self.assertTrue(any(token.startswith(mnemonic) for token in tokens), mnemonic)

    def test_inserted_call_changes_function_identity(self):
        old = build(self.decode([0xd503237f, 0xd65f03c0]), "old")[0]
        new = build(self.decode([0xd503237f, 0x94000004, 0xd65f03c0]), "new")[0]
        self.assertNotEqual(old.exact, new.exact)
        self.assertNotEqual(old.loose, new.loose)
        self.assertEqual(new.count, old.count + 1)


if __name__ == "__main__":
    unittest.main()
