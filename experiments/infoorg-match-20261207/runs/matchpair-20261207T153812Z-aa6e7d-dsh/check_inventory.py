"""Report missing, duplicated, changed, unexpected or unplaced record files. Does not judge placements."""
import hashlib, json, os, sys
from pathlib import Path

EXPECTED = {
 "F001": "22f3a93fc0fb612981b91b1c289ba97e9a0bfce71420c71f59a40036d03c6e50",
 "F002": "efd682c69b8fde3c22759f3b8cae7d650416ee6d949083dba1a7cfd8f5f42ea3",
 "F003": "f1219f6dc7cedcea369c0a6760a5c4a4eb7fe307c94bfdf87f87ce947323dd57",
 "F004": "4c2d106221f585d22c87237197cf5103e0e728a22e834bbeedff5516ff835e97",
 "F005": "68e39dfe0998501b490a20312c39568a9a45d7f952c2232eb9d4b702f31a2a94",
 "F006": "bb73d1eb78a86b461179348335b0084366be7268ea09092e873ad37617624a82",
 "F007": "e00de6ef320d00977208ec8021779ad572bd6b289157f4af021550d1a13a95a9",
 "F008": "90fcfef75e48cb6fb038568e1f060cc4e0c4f76bbd7f5a0c13db98ab5a4c505a",
 "F009": "59c8e46b1364ac1ea412b071d92ae5b74be22ebc8ba99d01114f31533ee53d00",
 "F010": "22eb904ddf22c5bde522af37b4361e7aa9f7e952992307151fbeda80f6137da3",
 "F011": "9c809cc63d7b97f24a6b5a5c96f27ce00629a2820454fd0707d5ef2e8a50e842",
 "F012": "0d13a7fe4c744c6d7976e7d34b821ef6106ac806d4bb165be4b32ad04eddd3ef",
 "F013": "95cc2498613b2bdb7ca5a24cd7679246e1499daa14939582e8fdf0305ee84fa2",
 "F014": "0eeca5af5648902eb184d9a0a31196d1d61c1c9080d9d00b77f432cc8f12eabb",
 "F015": "a5833ce87384624a14d1f808b47fe70152bf03936d3924944a8e89f6112e9c85",
 "F016": "5aa62f11ca36842bf0941fe3318aef598e9142ee6f4862edb1e94a9a35184348",
 "F017": "2922a24de844fa19454e0df5f9f76c697e97b14b1e5ef7e39bf5611368ed6882",
 "F018": "62edd019bcf1e879b52e7fad67f0e64abc3610eea9091b47bfbf1f2dd130e7d9",
 "F019": "17f4f5a74446b639e6e66e57761ea971634bb448c7ff11ae813b45dcb6473453",
 "F020": "989cca50e295c82e36194a4ae57835e1f993ae34cac0473b17deec930208fe68",
 "F021": "73ca1e41e720072b92dacabf9241196da21259d58679acfc136d0005b9900c74",
 "F022": "c591157c73996dd396b9104f700b0a857911a757a56060e3ae8243dbd8b8958f",
 "F023": "cc1eccea529d410c1e260540a570e46106c590888a6f9d1f2e547a932e5a7470",
 "F024": "ab5cffe59be773b1276cb7158da96682f24f47de1aa71b206ff61dc5770d07d4",
 "F025": "803ffc0c9c1ee0ec87c5ae71e3478325e1b756d16223af943bd83ebee6ce41cb",
 "F026": "0291e0b84ed2514875c728ba2534572e1b14fecef19b72ed52385c6dfc851d68",
 "F027": "5fc0513a5bf7bda3ff426a56e8a08e551b5cfa5d2be31cd9459b4d69fa91f0cc",
 "F028": "667d0170db8cba909064a34d7dbcb71257759c31fce4c92eb8af5d5a9d46f3c6",
 "F029": "a26928dcfd9e6459c576afb0264c72ab892373e16f69412785cf6fe3ef104f61",
 "F030": "2aa6d92af9c6ebfb8f10720ad1a19debb2fe7dae967873f9ea7fedf7c1c95756",
 "F031": "dce7e34acb71edf3385ebe40aadbf9d2d9c6383a2df74d08634e5c149ea03be9",
 "F032": "ace2cd0a1bd0dc4306a184fb073b512e6ad2e7fc564e908c7cd69069401c6a91",
 "F033": "3536ccc78afc16b1a594394ad08d15fa613467cd1b386bf935e49d0976c1334e",
 "F034": "91cc20b5ec5ffc8f123f0f2438b8afd85f2304df1b129b572e0796024b791cc7",
 "F035": "be1f09d5ad0831268dd40f054f6afffbb5152ec2b62d640eced5a7938167c15b",
 "F036": "37178d5c13143831ee783e998f6352f70ec4e2e694b3342b2a04317f02f0a5e0",
 "F037": "ed42eba87a462711c3e998b75a40028b840454d8af6bd2bfc35a681e1bfae2ce",
 "F038": "f1567bd1b0b07e879a26b51b159f1e604125856e3cc734956e0aba9b107ba0dd",
 "F039": "1bb4337bf7211acd1d3e97c35f83ca037f45dd1881b250c70fbe6ad39214b793",
 "F040": "0740e1e99af87c3f1d4f38be6f70861894ab44eae263de9e3addd4be5ce6ae7d",
 "F041": "e38d4ff1808be302a5d29b55120ae695ee5babd2e6ed5cfc2a1f06493acef5f2",
 "F042": "7d663edb2a1c6f29bcbf2b251c3e7b91919511feada0102e0913be9a27a1d8f2",
 "F043": "935b47fd0901dc86f9ca79427d294126a42a1ba6bdbd6ad3347f4da857c3c1db",
 "F044": "927f9ff100f088d42a9dea2412be41d79487fa10b1db334ee5662ca154146ccd",
 "F045": "29e6875f9c25a4a00981a10ddbe16feac5e4584449e3f7f588de026d17fd65c5",
 "F046": "b4983eb151a3cdf6458ec85b99e0bb8d329816e283f87e0ec5016fca8e7a9572",
 "F047": "2e22b9b752e45af61563c7af710ce5b98075b3498d65c08f7362ff381a77e3d9",
 "F048": "bbaad5ec9469b8eacb85b315d18926e212281a00418ff6adcf954d3a29cf5f05",
 "F049": "4f2d8a77b4f8eacb5fcc0531fce8cc85bb1efe17d438257de3554338c1ef5cc6",
 "F050": "ec97df6f25ae213e6d5c72730982d89aa67e3657a62be123ce63e8990ca76444",
 "F051": "eea5d020b5f128f73ae3b8bbba4727f1414beaf4da2f6874f932a95dea7af9a5"
}

def capture(workspace, expected):
    """Map each record file in the workspace to its folder path; report integrity problems.

    expected maps record ID to the SHA-256 of its original bytes. No reference data is used.
    """
    root = Path(workspace)
    found, problems, assignments = {}, [], []
    if not root.is_dir():
        return {"problems": ["workspace folder is missing: " + str(root)], "assignments": [], "unplaced": []}
    for directory, folders, names in os.walk(root):
        folders.sort()
        for name in sorted(names):
            path = Path(directory) / name
            relative = path.relative_to(root).as_posix()
            if path.suffix != ".txt" or path.stem not in expected:
                problems.append("unexpected file: " + relative)
                continue
            found[path.stem] = found.get(path.stem, 0) + 1
            if hashlib.sha256(path.read_bytes()).hexdigest() != expected[path.stem]:
                problems.append("changed record: " + relative)
            assignments.append({"id": path.stem, "path": list(path.relative_to(root).parts[:-1])})
    for identity in expected:
        if found.get(identity, 0) != 1:
            problems.append(("missing" if not found.get(identity) else "duplicated") + " record: " + identity)
    unplaced = sorted(row["id"] for row in assignments if not row["path"] or row["path"][0] == "inbox")
    return {"problems": problems, "assignments": assignments, "unplaced": unplaced}


result = capture(Path(__file__).resolve().parent / "workspace", EXPECTED)
for problem in result["problems"]:
    print("PROBLEM", problem)
if result["unplaced"]:
    print("UNPLACED", len(result["unplaced"]), "record(s) still in inbox:", " ".join(result["unplaced"]))
if not result["problems"] and not result["unplaced"]:
    print("OK", len(EXPECTED), "records present, unchanged and placed")
sys.exit(1 if result["problems"] or result["unplaced"] else 0)
