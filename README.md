# Google Translate Plugin
<!-- agent-hint
covers: what the plugin does, how to install it, how to select it and one Python example
source: ovos_google_translate_plugin/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) plugin translates text and detects the language of a text with Google Translate. It needs no API key. It needs an internet connection, and it sends your text to Google.

The package holds two plugins:

- `ovos-google-translate-plugin` translates text.
- `ovos-google-lang-detector-plugin` detects the language of a text.

## Install

```bash
uv pip install --prerelease=allow ovos-google-translate-plugin
```

PyPI holds only prerelease versions of this package, so the command allows prereleases. Run the command in the environment that runs OpenVoiceOS. Then restart OpenVoiceOS.

## Configuration

Add this to `~/.config/mycroft/mycroft.conf`:

```json
{
  "language": {
    "detection_module": "ovos-google-lang-detector-plugin",
    "translation_module": "ovos-google-translate-plugin"
  }
}
```

| Key | Default | Effect |
| :--- | :--- | :--- |
| `language.detection_module` | `ovos-lang-detector-plugin-server` | Selects the language detector. |
| `language.translation_module` | `ovos-translate-plugin-server` | Selects the translator. |

The defaults come from the `mycroft.conf` of [ovos-config](https://github.com/OpenVoiceOS/ovos-config). The plugin has no settings of its own.

The default configuration names these two plugins as fallbacks. [Configuration](docs/configuration.md#fallbacks) tells you when OVOS loads a fallback.

## Example

```python
from ovos_google_translate_plugin import GoogleLangDetectPlugin, GoogleTranslatePlugin

detector = GoogleLangDetectPlugin()
translator = GoogleTranslatePlugin()

language = detector.detect("Hola, como estas?")
text = translator.translate("Hola, como estas?", target="en", source="es")

print(language)
print(text)
```

`detect` and `translate` return `None` when they fail. Examine the result before you use it.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Configuration](docs/configuration.md) | Entry points, fallbacks, the data that goes to Google and the limits |
| [Use from Python](docs/python.md) | Each method, its return value and its failure value |
| [Translation plugins, OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/translation-plugins/) | Other translation and detection plugins for OVOS |

## Related projects

- [ovos-bidirectional-translation-plugin](https://github.com/OpenVoiceOS/ovos-bidirectional-translation-plugin) translates what the user says and what OVOS answers.
- [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager) finds and loads OVOS plugins, this one included.

## License

The code has the [Apache-2.0](LICENSE) license. The Google Translate service has its own terms.
