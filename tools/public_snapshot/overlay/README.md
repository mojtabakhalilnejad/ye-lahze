# ye-lahze-engine

Stage contract, validator and solver for a small puzzle game. Pure Dart, no Flutter dependency.

A stage is plain JSON: objects with a finite set of states, actions that change them, and a win condition. The validator visits every reachable world and reports unsolvable stages, dead ends and ambiguous touches. The format is described in [docs/STAGE_CONTRACT.md](docs/STAGE_CONTRACT.md).

The stages in `example/` are made-up test data. Game content is not part of this repository.

## Run

Needs Dart 3.14.

```sh
cd packages/stage_contract
dart pub get --enforce-lockfile
dart test
dart run bin/validate.dart example
```

## License

No license has been chosen yet, so all rights are reserved.
