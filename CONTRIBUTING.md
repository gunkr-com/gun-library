# Contributing

[한국어](CONTRIBUTING.ko.md)

Thank you for helping. You can add a resource with a pull request, or suggest one in an issue and leave the rest to the maintainer.

## What is accepted

- The resource is about AI or software development, and you can say when someone would open it.
- The link goes to the original, not to a copy or a repost.
- The summary and the note are in your own words, in English and Korean.
- The resource is not in the library yet. Two addresses count as the same if they differ only in `http` or `https`, upper or lower case in the host name, a slash at the end, the part after `#`, or tracking parameters such as `utm_source`.

## What is not accepted

- Copied text, images, long quotations or attached files from someone else's work.
- Advertising, referral links, and links to pirated or leaked material.
- Entries made up as examples. The format is shown only in [templates/](templates/).
- Private information, such as email addresses, keys, or paths from your own computer.

## If you can write only one language

[Suggest the resource in an issue](https://github.com/gunkr-com/gun-library/issues/new?template=suggest-resource.yml) in English or Korean. The maintainer adds the other language when the resource is accepted. A pull request needs both languages.

## Add a resource

You need Python 3.9 or later. Run the commands from the root of the repository.

1. Create the files. Choose a [topic](README.md#topics) and a short id in lowercase kebab-case. The id must be new in the whole library.

   ```sh
   python3 scripts/library.py new ai-agents my-resource
   ```

2. Replace every `{{FILL: ...}}` placeholder in the three new files.

   - `meta.json` holds the facts: the original address, the authors, the type, the tags, the status and the dates. Do not repeat them in the notes. If the author is unknown, leave `authors` as `[]`.
   - `README.md` holds the English note and `README.ko.md` holds the Korean note. Keep the headings and their order, and say the same thing in both.
   - Set `status` to what you really did. The [README](README.md#types-tags-and-status) explains each value.

3. Write the lists and the index again.

   ```sh
   python3 scripts/library.py build
   ```

4. Check the result. Fix what it reports, then run `build` and `check` again until there are no problems.

   ```sh
   python3 scripts/library.py check
   ```

5. Open a pull request that includes the generated files.

To see whether the original addresses open, run `python3 scripts/library.py check --online`. Some sites refuse automatic visits. The command shows those as warnings, and you can open them in a browser yourself.

## Write the summary

- Write one sentence that says what a reader will find. The title already says what it is called.
- Use your own words. Do not paste the abstract or the introduction.
- Prefer a concrete fact to praise. Leave out words such as "best" or "must-read".
- Make the English and Korean summaries say the same thing. Each one should read naturally, so do not translate word for word.

## Make a collection

A collection needs resources that are already in the library.

1. Create the files.

   ```sh
   python3 scripts/library.py new-collection my-collection
   ```

2. List the resource ids in `meta.json`. In both notes, link to each of them in reading order and say why it is there.
3. Run `build` and `check` as above, then open a pull request.

## Change the tool

If you change `scripts/library.py`, add a test and run them all.

```sh
python3 -m unittest discover -s tests
```

Your contribution is published under the [MIT License](LICENSE).
