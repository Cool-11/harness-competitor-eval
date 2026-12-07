"""Report missing, duplicated, changed, unexpected or unplaced record files. Does not judge placements."""
import hashlib, json, os, sys
from pathlib import Path

EXPECTED = {
 "F001": "455c17548a8aca7a1a2aec86f05732f38121dde9c467fcc5cb4333373b1fd5d1",
 "F002": "a2d19bf37a0a21840a904c72aca53787e3ba14aeb938ec33f0a5a9f71e67cc74",
 "F003": "b2b78488d55bba7f3f8071e48d67b264fca860b7974879b72d917e4d5cbc6540",
 "F004": "4eee581af4f2c438d2bdc97e0f9300eb2a4dffc6bd619b79973db6d2d00429e1",
 "F005": "fa56d6103dd7304968e573207ea43453f532f1ac5e399ce16558edfe8a3d7b76",
 "F006": "16daee2ccfa48a70ab1567f4e43c71882bbc938b38510119a1f77fc6233b568a",
 "F007": "b75e675dc08583d22c9848c573b6b064a2aa384e7c30c40a51e89966d5efe0be",
 "F008": "68d77e6f60aeceb0e05a4de6306ac89089ecf137a77c26959b74887a94fb9ec6",
 "F009": "f45a3e9ae5e2fe5ee59937b130b4db1a863b7fe5531cf686af534d1b437daed9",
 "F010": "f3915e3d55ac7cc95b999b041a2d096b61f8da8feab43faae4c8c2e9ae72963e",
 "F011": "a26842b41478af8755f23ed270efca6a8504af535203a4b453121b662615ed13",
 "F012": "a5dc821422ababec9688c2acababaca899434a3434ea3d6d42e99aa2dc9efc8c",
 "F013": "d9984ace7fc4158fe3ffd1ceca8f41911c97c8f0043a30d758ac43634c6acc50",
 "F014": "2c92c6cecd37be927febe095a02bdbe162b00f64499bc0d0f6f1e046a21ebe45",
 "F015": "220035460e68d6bd418b079c8e3ab3f43148b700161b54b64cde383aaf3f22d8",
 "F016": "63b07b036b2046a6bb014eb892c8494434c307a9375598b6e9ceacd9a828be28",
 "F017": "1198f880b5d4d62bfeed414d9f51b9f202977cdcf1e2bd479c155c820790d4f0",
 "F018": "ed76126f9eec1acd1c4d63f1b65cc5d2aabf7bb654f86bdec60168f294fd9700",
 "F019": "2fd9182a713d1c1515268a2c24c3dab72bf4032f45c44a76512f10ca9bc1aa55",
 "F020": "33d4ad242e26b4df5707ce2f147321f994bde866af6e32153824ecc14fa19b04",
 "F021": "6b6ffacdbea4911dbbc297b9c99b1e0179238bc706d64d45f4aa3680be16afac",
 "F022": "98ede58d7ceb3724494158f8936ecf73b8fe5801f7d263b7778f751583c18b68",
 "F023": "71c92781b29a10c182d2ab769e30d4a8a1262e63a9d16df23f79fb8a197acc4f",
 "F024": "9dfb2842493fe50b0ab50293a8c8979482f6e12a681697293f913455b1ec6902",
 "F025": "e544d6f969bb52eb8edf545a37afe89ad13374a94c3cd43327a9cc3e2185cd62",
 "F026": "45e8978bf5f1ff4ca60cfadfade72563d9a8e49cf126fed8c77e122a5105897a",
 "F027": "5f2684c7ab4a13fb38c03b26dd805656e3207a02bcc266d8b8d64eb6a26382d9",
 "F028": "e733cb18859e29d87ce2d66c7e33d1df8cb72dcd1e182e04366b0d726e1c8849",
 "F029": "a95d03b7b3e291dc64addf8e974f62a16a936f17db8f39191112a05085ba75dc",
 "F030": "c64b9885d5470fcabca06af14e8810efa747407ff3727182d89309b2ecd8eb8e",
 "F031": "c02fa3073433a6c1538a0aaeb7ce988eb3dd8838d1054731bca47ac75f2f4bef",
 "F032": "5c37d2d012c4c5f1dffdc8e4d7d26e4bde3dd9e64b0747e8d0fbf378e3cb752d",
 "F033": "c1621d2888d941711fb1cde2eb81e010e1c890800c678008f583d6d22068af80",
 "F034": "f8f2d5d479819733aea41ecb6346d82bf4d684df7c39d41311b70f941428d6d1",
 "F035": "27f209577e47e77cca54f174ef791798e9593988801abcff7096057509357f51",
 "F036": "bbeb4e1de76922efde3da4ac2da8be2ea9fbb971bc7dcab6cd454eaaa0d8e12a"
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
