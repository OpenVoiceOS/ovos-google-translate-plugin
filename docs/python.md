# Use from Python
<!-- agent-hint
covers: the methods of the two classes, their return values and their failure values
source: ovos_google_translate_plugin/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

This page is for a program that calls the two classes. To select the plugins for OVOS, see [Configuration](configuration.md).

## Example

```python
from ovos_google_translate_plugin import GoogleLangDetectPlugin, GoogleTranslatePlugin

detector = GoogleLangDetectPlugin()
translator = GoogleTranslatePlugin()

# a dict with one language, or an empty dict
probabilities = detector.detect_probs("Bom dia")

# Google detects the source language
one = translator.translate("Bom dia", target="en")

# a list: give a copy, because translate_list writes into the list
texts = ["Bom dia", "Boa noite"]
many = translator.translate_list(list(texts), "en", "pt")
```

## Methods

| Method | Returns | On failure |
| :--- | :--- | :--- |
| `GoogleLangDetectPlugin.detect(text)` | the language code that Google gives | `None` |
| `GoogleLangDetectPlugin.detect_probs(text)` | a dict with that code and the value `1.0` | `{}` |
| `GoogleTranslatePlugin.translate(text, target="", source="auto")` | the translated string | `None` |
| `GoogleTranslatePlugin.supported_translations(source_lang)` | an empty set | no request, no failure |

The methods raise no error when the request fails. Examine the result.

The value `1.0` from `detect_probs` is a constant. It does not measure how sure Google is.

Call `supported_translations` on an object, not on the class.

## Rules for translate

- Always give `target`. Its default is an empty string, and the plugin does not read a target language from the configuration.
- Give one string. `translate` returns one result, also when you give a list.
- The plugin sends your language codes to Google without a change. An empty `source` becomes `auto`.

## Lists and dicts

`GoogleTranslatePlugin` gets two more methods from the `LanguageTranslator` class of [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager):

- `translate_list(data, lang_tgt, lang_src="en")` translates each string of a list.
- `translate_dict(data, lang_tgt, lang_src="en")` translates each string value of a dict.

The two methods call `translate` for each string, one request at a time. They write the results into the object that you give, and they return that object. A string that fails becomes `None`.

---
[← Configuration](configuration.md) · [Home](index.md)
