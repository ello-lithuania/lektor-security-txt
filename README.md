# lektor-security-txt

A [Lektor](https://www.getlektor.com/) plugin that generates
`/.well-known/security.txt` ([RFC 9116](https://www.rfc-editor.org/rfc/rfc9116))
when your site is built, so security researchers know how to reach you.

## Installation

```sh
lektor plugins add lektor-security-txt
```

## Configuration

Create `configs/security-txt.ini`:

```ini
[security]
contact = security@example.com, https://example.com/contact/
preferred_languages = en, lt
canonical = https://example.com/.well-known/security.txt
policy = https://example.com/security-policy/
expires_days = 180
```

| Option | Meaning |
|---|---|
| `contact` | Required. E-mail addresses or `https://`, `mailto:`, `tel:` URIs, comma separated. |
| `encryption`, `acknowledgments`, `canonical`, `policy`, `hiring` | Optional URIs, comma separated. |
| `preferred_languages` | Optional language tags, e.g. `en, lt`. |
| `expires_days` | Lifetime of the file, 1-365 days (default 180). |

The `Expires` field is recalculated on every build, so rebuild and deploy the
site before it runs out. Nothing is written when `contact` is empty or a value
is invalid; the build output says why.

## Author

Made by Justas, [kokybiskasvetaine.lt](https://kokybiskasvetaine.lt/en/).

## License

MIT
