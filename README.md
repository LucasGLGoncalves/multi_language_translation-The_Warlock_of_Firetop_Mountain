# The Warlock of Firetop Mountain: multi-language fan translation

Play **The Warlock of Firetop Mountain** (Tin Man Games, Steam, Windows) in your language. Copy one folder into the game, run the `.bat` file of the language you want, and play. You can switch languages or go back to English at any time.

This is an unofficial, free fan project. It contains only the translations and small patches, not the game, so you need your own copy.

## Languages

| Language | Run this file | Status |
|---|---|---|
| Português (Brasil) | `PORTUGUES-BRASIL.bat` | Complete, tested in the game |
| Português (Portugal) | `PORTUGUES-PORTUGAL.bat` | Complete, not yet reviewed in the game |
| Français | `FRANCAIS.bat` | Complete, not yet reviewed in the game |
| Español | `ESPANOL.bat` | Complete, not yet reviewed in the game |
| Deutsch | `DEUTSCH.bat` | Complete, not yet reviewed in the game |
| English (original) | `ENGLISH-ORIGINAL.bat` | Restores the original files |

"Not yet reviewed in the game" means that the whole text is translated, but nobody has played through it yet. You may find a clumsy sentence or a label that does not fit its button. [Reports are welcome](#found-a-mistake).

**Translated:** the whole adventure with every hero's story, items, moves, enemies, achievements, biographies, menus, tutorials and combat messages.

**Still in English:** text drawn inside images, the news that the game downloads, and the titles of the books in the series.

## Install

1. Run the game once, wait for the main menu, and close it. This creates the `Documents` folder that the translation needs.
2. On this page, click **Code > Download ZIP** and extract the file.
3. In Steam, right-click the game and choose **Manage > Browse local files**. The game folder opens.
4. Copy the `translator` folder into the game folder, next to `The Warlock of Firetop Mountain.exe`.
5. Open `translator` and double-click the `.bat` file of your language.
6. Wait for `Done! Start the game from Steam.` and start the game.

```
The Warlock of Firetop Mountain/
├── The Warlock of Firetop Mountain.exe
├── Documents/
├── The Warlock of Firetop Mountain_Data/
└── translator/          <- the folder you copied
    ├── DEUTSCH.bat
    ├── ENGLISH-ORIGINAL.bat
    └── ...
```

**Switch languages:** close the game and run another `.bat` file.

**Go back to English:** run `ENGLISH-ORIGINAL.bat`.

**Update:** copy the new `translator` folder over the old one, without deleting the old one, and run the `.bat` file again.

**Uninstall:** run `ENGLISH-ORIGINAL.bat`, then delete the `translator` folder.

The installer checks the game files before it changes anything. It keeps the original files in `translator/originals`, so do not delete that folder while a translation is installed.

## Troubleshooting

| Message or problem | What to do |
|---|---|
| `Documents/... is missing` | Run the game once from Steam, close it and try again. |
| `is from another game version or was modified` | In Steam, open **Properties > Installed Files** and verify the integrity of the game files. Then try again. If the message comes back, the game was updated and needs a new patch: please [open an issue](../../issues). |
| `no backup of ... was found` | Verify the integrity of the game files in Steam, then try again. |
| `put the 'translator' folder inside the game folder` | The folder is in the wrong place. See step 4. |
| The game is in English again | Steam restored the original files. Run the `.bat` file of your language again. |

## Found a mistake?

[Open an issue](../../issues) with the language, a screenshot and, if you can, the section number. Cut-off text, odd sentences and typos all count.

You can also fix it yourself. The texts are in `translations/<language>/` and pull requests are welcome.

The translations were made with the help of AI (Claude), so reviews by native speakers are especially useful.

## Support my work

The translation is free and always will be. If you enjoyed it, you can buy me a coffee or make a donation. It is optional, unlocks nothing, and helps me keep my independent projects going.

[![Buy me a coffee on Ko-fi](https://img.shields.io/badge/Ko--fi-Buy_me_a_coffee-FF5E5B?style=for-the-badge&logo=kofi&logoColor=white)](https://ko-fi.com/lucasgabriellimagonalves)
[![Donate with PayPal](https://img.shields.io/badge/PayPal-Donate-00457C?style=for-the-badge&logo=paypal&logoColor=white)](https://www.paypal.com/donate/?business=RV7J8S4CUN3BA&no_recurring=0&item_name=Your+support+helps+me+keep+my+independent+projects+alive%2C+develop+new+ideas%2C+and+share+my+creations+with+the+community.&currency_code=BRL)

## What is in this repository

| Folder | Contents |
|---|---|
| `translator/` | What players need: the `.bat` files, the installer and the patches |
| `translations/` | The translated texts, one folder per language |
| `tools/` | Scripts to extract the English text, build a translation and create its patch |

## Add a new language

You need Windows, Python 3.10+, the .NET 8 SDK and an **unmodified** copy of the game that has been run at least once. If a translation is installed, run `ENGLISH-ORIGINAL.bat` first.

**1. Extract the English text from your copy**

```
pip install UnityPy TypeTreeGeneratorAPI
cd tools
python extract.py "C:/path/to/The Warlock of Firetop Mountain" original
```

**2. Translate**

Copy the files from `tools/original/` to `translations/<language>/`. Add `code.txt` and `words.txt` from another language, such as `translations/fr`. Then write your translation after the last `|` on each line, replacing any text that is already there. Keep everything before it.

| File | Contents | Format |
|---|---|---|
| `book.txt` | The whole adventure | `id\|translation` |
| `meta.txt` | Items, moves, achievements, biographies | `id.field\|translation` |
| `config.txt` | Tutorials and system messages | `key\|translation` |
| `interface.txt` | Buttons and labels | `English\|translation` |
| `names.txt` | Enemies, combat moves, map names | `English\|translation` |
| `code.txt` | Text inside the game code | `Class\|English\|translation` |
| `words.txt` | Compass directions and stat names | `English\|translation` |

Lines missing from `book.txt` stay in English, so you can test early.

**3. Check and build**

```
python check.py original ../translations/<language>
python build.py "C:/path/to/The Warlock of Firetop Mountain" ../translations/<language> output
```

The translated game files are written to `tools/output/`. Your copy of the game is not changed.

**4. Create the patch and the `.bat` file**

Add your language to `tools/languages.json`, then run:

```
powershell -ExecutionPolicy Bypass -File make_patch.ps1 "C:/path/to/The Warlock of Firetop Mountain" output <language>
```

Test it with your own copy, then open a pull request.

### Rules that keep the game working

- Keep tags (`<b>`, `<i>`, `<thought>`), variables (`<insert>`, `<name>`) and `\n` exactly as they are.
- In `config.txt`, leave IDs, colors, file names and number lists alone, and delete the lines you do not translate. Never translate values such as `Skill`, `Stamina` and `Luck` in the `... statid` keys.
- In `location display names`, translate only what comes after each `:`, and do not add `,` or `:`.
- Do not use `:` in achievement names.
- The large decorated first letter has no accents. If a paragraph starts with one, use an unaccented letter.
- Do not translate placeholders such as `This section appears to be blank`.
- The game fonts cover Western European accents. Other alphabets, such as Japanese or Cyrillic, need a font replacement, which these tools do not do.

Please do not publish the `original/` or `output/` folders or complete game files. Share only your translation and the patch.

## Related project

The Brazilian Portuguese translation also has its own repository, with instructions in Portuguese: [traducao-The_Warlock_of_Firetop_Mountain](https://github.com/LucasGLGoncalves/traducao-The_Warlock_of_Firetop_Mountain).

## Disclaimer

Free fan project, not affiliated with or endorsed by Tin Man Games, Steve Jackson or Ian Livingstone. *Fighting Fantasy* and *The Warlock of Firetop Mountain* belong to their respective owners. Donations support the author's independent projects. They are not payment for the game or for this translation.
