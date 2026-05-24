# Regex cheatsheet

## Basics

`.` matches any character, `\d` a digit, `\w` a word character, `\s` whitespace. `^` and `$` anchor to the start and end of the line.

## Quantifiers

`*` is zero or more, `+` is one or more, `?` is zero or one, `{2,4}` is two to four. They are greedy by default; add `?` after them (`.*?`) to match as little as possible.

## Groups

`(abc)` captures, `(?:abc)` groups without capturing, `(?P<year>\d{4})` names the group in Python. Use `|` for alternatives.

## Python reminders

Use raw strings, `r"\d+"`, so backslashes survive. `re.findall` returns the groups if the pattern has any, which surprises people.
