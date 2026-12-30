import 'dart:convert';
import 'dart:io';

import 'package:stage_contract/stage_contract.dart';
import 'package:test/test.dart';

typedef Json = Map<String, Object?>;

/// Two switches; the lamp needs both, in order a then b.
Json base() => {
  'schemaVersion': 1,
  'id': 'test-stage',
  'chapter': 'home',
  'order': 1,
  'mechanic': 'order',
  'title': 'آزمون',
  'prompt': 'چراغ را روشن کن.',
  'objects': [
    for (final (id, x) in [('a', 0.0), ('b', 0.5)])
      {
        'id': id,
        'layer': 1,
        'rect': {'x': x, 'y': 0.1, 'w': 0.3, 'h': 0.3},
        'initial': 'off',
        'states': {
          'off': {'sprite': 'off', 'label': 'خاموش'},
          'on': {'sprite': 'on', 'label': 'روشن'},
        },
      },
  ],
  'actions': [
    {
      'id': 'press-a',
      'gesture': 'tap',
      'object': 'a',
      'label': 'کلید اول',
      'set': {'a': 'on'},
    },
    {
      'id': 'press-b',
      'gesture': 'tap',
      'object': 'b',
      'label': 'کلید دوم',
      'when': {'object': 'a', 'state': 'on'},
      'set': {'b': 'on'},
    },
  ],
  'win': {
    'all': [
      {'object': 'a', 'state': 'on'},
      {'object': 'b', 'state': 'on'},
    ],
  },
  'hints': ['یک', 'دو'],
  'why': 'چون هر دو لازم بود.',
  'joke': 'روشن شد!',
  'solution': ['press-a', 'press-b'],
};

Json obj(Json s, int i) => (s['objects']! as List<Object?>)[i]! as Json;
Json act(Json s, int i) => (s['actions']! as List<Object?>)[i]! as Json;

void rejects(String name, void Function(Json) change, String message) {
  test('parser rejects $name', () {
    final s = base();
    change(s);
    expect(
      () => parseStage(s),
      throwsA(
        isA<ContractException>().having((e) => '$e', 'text', contains(message)),
      ),
    );
  });
}

void invalid(
  String name,
  void Function(Json) change,
  String message, {
  Set<String>? sprites,
}) {
  test('validator reports $name', () {
    final s = base();
    change(s);
    expect(
      validateStage(parseStage(s), knownSprites: sprites),
      contains(contains(message)),
    );
  });
}

void main() {
  test('base stage is valid and solved in two steps', () {
    final s = parseStage(base());
    expect(validateStage(s, knownSprites: {'on', 'off'}), isEmpty);
    expect(solve(s).shortest, ['press-a', 'press-b']);
  });

  rejects('a future version', (s) => s['schemaVersion'] = 2, 'unsupported');
  rejects('unknown keys', (s) => s['script'] = 'eval()', 'unknown keys');
  rejects('a missing key', (s) => s.remove('why'), 'is missing');
  rejects(
    'an unknown gesture',
    (s) => act(s, 0)['gesture'] = 'shake',
    'must be one of',
  );
  rejects(
    'a drag without target',
    (s) => act(s, 0)['gesture'] = 'drag',
    'required for drag',
  );
  rejects(
    'a tap with target',
    (s) => act(s, 0)['target'] = 'b',
    'required for drag',
  );
  rejects(
    'a rect outside the scene',
    (s) => (obj(s, 1)['rect']! as Json)['x'] = 0.9,
    'inside the scene',
  );
  rejects('a path as sprite id', (s) {
    ((obj(s, 0)['states']! as Json)['on']! as Json)['sprite'] = '../secret';
  }, 'not a valid id');
  rejects('duplicate object ids', (s) => obj(s, 1)['id'] = 'a', 'duplicate');
  rejects(
    'duplicate action ids',
    (s) => act(s, 1)['id'] = 'press-a',
    'duplicate',
  );
  rejects('an empty condition', (s) => s['win'] = {'all': <Object>[]}, 'list');
  rejects('deep nesting', (s) {
    Object c = {'object': 'a', 'state': 'on'};
    for (var i = 0; i < 6; i++) {
      c = {'not': c};
    }
    s['win'] = c;
  }, 'too deeply');

  invalid('an unknown win state', (s) {
    s['win'] = {'object': 'a', 'state': 'broken'};
  }, 'unknown state a.broken');
  invalid(
    'an unknown action object',
    (s) => act(s, 0)['object'] = 'ghost',
    'unknown object "ghost"',
  );
  invalid('a missing sprite', (_) {}, 'not in manifest', sprites: {'on'});
  invalid('a silent no-op', (s) => act(s, 0).remove('set'), 'says nothing');
  invalid('one hint only', (s) => s['hints'] = ['یک'], 'two hints');
  invalid(
    'a tiny touch area',
    (s) => (obj(s, 0)['rect']! as Json)['w'] = 0.1,
    'smaller than 48dp',
  );
  invalid(
    'overlapping touch areas',
    (s) => (obj(s, 1)['rect']! as Json)['x'] = 0.2,
    'overlap',
  );
  invalid('an already won stage', (s) {
    s['win'] = {'object': 'a', 'state': 'off'};
  }, 'already won');
  invalid('an unsolvable stage', (s) {
    act(s, 1)['when'] = {
      'not': {'object': 'b', 'state': 'off'},
    };
  }, 'unsolvable');
  invalid('a dead end', (s) {
    // Pressing b first is allowed but blocks a for good.
    act(s, 1).remove('when');
    act(s, 0)['when'] = {'object': 'b', 'state': 'off'};
  }, 'dead end after: press-b');
  invalid('an unreachable action', (s) {
    act(s, 0)['when'] = {'object': 'b', 'state': 'off'};
    (s['actions']! as List<Object?>).add({
      'id': 'never',
      'gesture': 'tap',
      'object': 'a',
      'label': 'هیچ‌وقت',
      'when': {
        'all': [
          {'object': 'a', 'state': 'off'},
          {'object': 'b', 'state': 'on'},
        ],
      },
      'feedback': 'نه',
    });
  }, 'never: can never be performed');
  invalid(
    'a solution that is not available',
    (s) => s['solution'] = ['press-b'],
    'not available',
  );
  invalid(
    'a solution that stops early',
    (s) => s['solution'] = ['press-a'],
    'does not reach the goal',
  );
  invalid(
    'a solution that runs on',
    (s) => s['solution'] = ['press-a', 'press-b', 'press-a'],
    'continues after the goal',
  );

  test('solver says so when the limit stops it', () {
    expect(solve(parseStage(base()), limit: 1).exhausted, isFalse);
  });

  test('"any" accepts either branch', () {
    final s = base();
    s['win'] = {'any': (s['win']! as Json)['all']};
    s['solution'] = ['press-a'];
    act(s, 1).remove('when');
    expect(validateStage(parseStage(s)), isEmpty);
  });

  test('pack rejects repeated ids and slots', () {
    final s = parseStage(base());
    expect(validatePack([s, s]), hasLength(2));
  });

  group('example', () {
    for (final f in Directory('example/stages').listSync().cast<File>()) {
      final s = parseStage(jsonDecode(f.readAsStringSync()));
      test('${s.id} is valid', () => expect(validateStage(s), isEmpty));
      test('${s.id}: wrong moves never win and never block', () {
        final wrong = s.actions.where((a) => !s.solution.contains(a.id));
        var w = s.initialWorld;
        for (final a in [...wrong, ...wrong]) {
          if (!a.enabled(w)) continue;
          w = a.apply(w);
          expect(s.win.eval(w), isFalse, reason: a.id);
          expect(a.feedback, isNotNull, reason: a.id);
        }
        for (final id in s.solution) {
          w = s.actions.firstWhere((a) => a.id == id).apply(w);
        }
        expect(s.win.eval(w), isTrue);
      });
    }
  });
}
