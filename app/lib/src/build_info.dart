/// Set by `tool/build_apk.sh`; "dev" for any other build.
const sourceSha = String.fromEnvironment('SOURCE_SHA', defaultValue: 'dev');

/// Version shown to players. Empty for a test build, which shows its source.
const appVersion = String.fromEnvironment('APP_VERSION');
