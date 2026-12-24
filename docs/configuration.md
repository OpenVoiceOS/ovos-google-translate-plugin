# Configuration
<!-- agent-hint
covers: how OVOS selects the plugins, what they send to Google and what their limits are
source: ovos_google_translate_plugin/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: python.md
-->

This page tells you how OVOS selects the two plugins, what they send to Google and what they cannot do.

## Entry points

| Entry point name | Group | Class | Configuration key |
| :--- | :--- | :--- | :--- |
| `ovos-google-translate-plugin` | `opm.lang.translate` | `GoogleTranslatePlugin` | `language.translation_module` |
| `ovos-google-lang-detector-plugin` | `opm.lang.detect` | `GoogleLangDetectPlugin` | `language.detection_module` |

Put the entry point name in `mycroft.conf`. The [README](../README.md#configuration) shows the configuration block.

The two plugins read no configuration key of their own.

## Fallbacks

The default `mycroft.conf` of [ovos-config](https://github.com/OpenVoiceOS/ovos-config) selects the server plugins and names the Google plugins as their fallbacks:

```json
{
  "language": {
    "detection_module": "ovos-lang-detector-plugin-server",
    "translation_module": "ovos-translate-plugin-server",
    "ovos-translate-plugin-server": {
      "fallback_module": "ovos-google-translate-plugin"
    },
    "ovos-lang-detector-plugin-server": {
      "fallback_module": "ovos-google-lang-detector-plugin"
    }
  }
}
```

The default file also names `ovos-lang-detector-plugin-cld3` as the fallback of the Google detector.

OVOS loads a fallback only when it cannot load the selected plugin. A request that fails does not start a fallback.

Before version 3.3.4a1 of `ovos-plugin-manager`, a fallback also needs its own block in the `language` section. The default file has a block for the Google detector, but none for the Google translator. With such a version, add this to `mycroft.conf`:

```json
{
  "language": {
    "ovos-google-translate-plugin": {}
  }
}
```

Version 3.3.4a1 is a prerelease. `ovos-core` 2.1.1 accepts only `ovos-plugin-manager` versions below 3.0.0, so it needs this block.

## Data that goes to Google

Each call sends an HTTP GET request to `https://clients5.google.com/translate_a/t`. The request has these parameters:

| Parameter | Value |
| :--- | :--- |
| `client` | `dict-chrome-ex` |
| `sl` | the source language, or `auto` |
| `tl` | the target language |
| `q` | your text |

The text is part of the request URL. The request has the `User-Agent` header of a desktop Chrome browser.

To detect a language, the plugin sends the text with `sl=auto` and `tl=en`. It keeps the detected language and drops the translation.

## Limits

- The plugin needs an internet connection.
- The plugin sets no timeout on the request. A call can block while the network does not answer. See [issue #25](https://github.com/OpenVoiceOS/ovos-google-translate-plugin/issues/25).
- The address is not the address of the Google Cloud Translation API. The plugin has no setting for an API key.
- The two plugins report no language list. `available_languages` is an empty set.

## Programs that use the plugin

A program gets the selected translator and detector from [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager). Two examples:

- [ovos-bidirectional-translation-plugin](https://openvoiceos.github.io/beta-technical-manual/bidirectional-translation/) translates utterances and spoken answers.
- A [solver plugin](https://openvoiceos.github.io/beta-technical-manual/agent-plugins/#deprecated-solver-types) with translation enabled translates questions and answers. The solver classes are deprecated.

---
[Home](index.md) · [Use from Python →](python.md)
