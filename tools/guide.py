"""Read-only navigation over an explicit local manifest. Python 3.10+."""
import argparse
import json
import sys
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def parts(value):
    require(isinstance(value, str) and value.strip(), "expected a relative path")
    nodes = value.split("/")
    require(not any(s in ("", ".", "..") or ":" in s or "\\" in s for s in nodes),
            f"invalid path: {value}")
    return tuple(nodes)


class Guide:
    def __init__(self, manifest):
        source = Path(manifest).resolve(strict=True)
        self.base = source.parent
        data = json.loads(source.read_text(encoding="utf-8-sig"))
        self.limit = data["byte_limit"]
        require(type(self.limit) is int and self.limit > 0, "invalid byte limit")
        self.cases = data["cases"]
        require(isinstance(self.cases, list) and self.cases, "missing regression cases")
        self.cards = {}
        self.paths = {}
        self.words = {}
        for card in data["modules"]:
            key = card["id"]
            require(isinstance(key, str) and key.strip() and key not in self.cards,
                    f"invalid or repeated id: {key}")
            area = parts(card["area"])
            require(area not in self.paths, f"duplicate area: {area}")
            self.paths[area] = key
            self.cards[key] = card
            self.size(card["card"])
            require(isinstance(card["terms"], list) and card["terms"], "missing terms")
            for word in card["terms"]:
                require(isinstance(word, str) and word.strip(), "empty term")
                self.words.setdefault(word.strip().casefold(), set()).add(key)
        require(self.cards, "empty module catalog")
        self.reverse = {key: [] for key in self.cards}
        for key, card in self.cards.items():
            require(isinstance(card["uses"], list), "expected a list of providers")
            for edge in card["uses"]:
                dest = edge["provider"]
                require(dest in self.cards and dest != key, f"invalid provider: {dest}")
                require(edge["kind"].strip(), "missing relationship type")
                self.size(edge["basis"])
                self.reverse[dest].append(key)

    def size(self, value):
        path = self.base.joinpath(*parts(value)).resolve(strict=True)
        require(path.is_relative_to(self.base) and path.is_file(), f"invalid file: {value}")
        return path.stat().st_size

    def find(self, *, task=None, path=None, impact=None, expand=False):
        require(sum(v is not None for v in (task, path, impact)) == 1, "choose one input")
        require(type(expand) is bool and not (expand and impact is not None),
                "invalid expansion")
        chosen = set()
        reasons = []
        state = "matched"
        if impact is not None:
            require(impact in self.cards, f"unknown module: {impact}")
            state = "impact"
            queue = [impact]
            seen = {impact}
            for provider in queue:
                for user in self.reverse[provider]:
                    if user not in seen:
                        seen.add(user)
                        queue.append(user)
                        chosen.add(user)
                        reasons.append(f"{user} -> {provider}")
        elif path is not None:
            segments = parts(path)
            for count in range(len(segments), 0, -1):
                place = segments[:count]
                if place in self.paths:
                    chosen.add(self.paths[place])
                    reasons.append("/".join(place))
                    break
        else:
            hits = {word: ids for word, ids in self.words.items() if word in task.casefold()}
            for word, ids in hits.items():
                if len(ids) == 1:
                    chosen.update(ids)
                    reasons.append(word)
            # A shared word is resolved only by a specific hit in its own group.
            specific = chosen.copy()
            for word, ids in hits.items():
                if len(ids) > 1 and ids.isdisjoint(specific):
                    state = "ambiguous"
                    chosen.update(ids)
                    reasons.append(word)
        if not chosen and state == "matched":
            state = "missing"
        ids = [key for key in self.cards if key in chosen]
        reads = []
        if state in ("matched", "impact"):
            reads = [self.cards[key]["card"] for key in ids]
            if expand:
                for key in ids:
                    for edge in self.cards[key]["uses"]:
                        reads.extend([self.cards[edge["provider"]]["card"], edge["basis"]])
            reads = list(dict.fromkeys(reads))
        total = sum(self.size(item) for item in reads)
        return dict(status=state, ids=ids, read=reads, reasons=reasons,
                    bytes=total, over_budget=total > self.limit)

    def check(self):
        for key, card in self.cards.items():
            require(self.size(card["card"]) <= self.limit, f"over budget: {key}")
        for index, case in enumerate(self.cases, 1):
            query = {k: case[k] for k in ("task", "path", "impact", "expand") if k in case}
            result = self.find(**query)
            for field in ("status", "ids", "read"):
                require(result[field] == case[field],
                        f"case {index}: unexpected {field}: {result[field]}")
            require(not result["over_budget"], f"case {index}: over budget")
        return {"passed": len(self.cases)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--task")
    group.add_argument("--path")
    group.add_argument("--impact")
    group.add_argument("--check", action="store_true")
    parser.add_argument("--expand", action="store_true")
    args = parser.parse_args()
    if args.expand and (args.check or args.impact is not None):
        parser.error("--expand requires --task or --path")
    try:
        guide = Guide(args.manifest)
        result = guide.check() if args.check else guide.find(
            task=args.task, path=args.path, impact=args.impact, expand=args.expand)
    except (ValueError, OSError, KeyError, TypeError, AttributeError, RuntimeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(result.get("over_budget") or result.get("status") in ("ambiguous", "missing"))


if __name__ == "__main__":
    sys.exit(main())
