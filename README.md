# band_sanitize.py

Makes zipped iOS GarageBand projects safe for Windows and NAS drives.

It replaces `\ : * ? " < > |` with `-` in file and folder names, replaces trailing
dots and spaces with `_`, adjusts names Windows reserves (such as CON), and
updates the matching references inside the project. Audio is not edited and your
original zip is not changed.

Unofficial tool: always keep your originals until you have tested the result.

## 1. Zip your project (iPhone or iPad)
1. Open the Files app and find your project (usually GarageBand for iOS).
2. Long-press it and tap **Compress**. You can select several projects first.
3. Give the zip a simple name without spaces, such as `needfix.zip`.

## 2a. Run it on GitHub Codespaces
1. Upload `band_sanitize.py` to your repository: **Add file > Upload files >
   Commit changes**.
2. On the repository page choose **Code > Codespaces > Create codespace on main**.
3. Drag your project zip into the file list on the left. Wait for the upload to finish.
4. In the terminal at the bottom, type:

       python band_sanitize.py needfix.zip

5. Right-click `needfix_safe.zip` and choose **Download**.
6. Delete the codespace at github.com/codespaces to save your storage allowance.

Do not commit your project zips. GitHub blocks files over 100 MB, and anything
in a public repository can be seen by others.

## 2b. Or run it on a Windows PC
1. Install Python 3 from python.org.
2. Put `band_sanitize.py` and your zip in the same folder. Do not unzip the project.
3. Open that folder, click the address bar, type `cmd` and press Enter.
4. Type:

       py band_sanitize.py needfix.zip

   For several zips, list them all: `py band_sanitize.py one.zip two.zip`

If a name contains spaces, put it in quotes: `"my songs.zip"`

## 3. Check the result
1. Copy `needfix_safe.zip` to a new folder in Files and tap it to unzip.
2. Open each project in GarageBand and play it all the way through.
3. Only then delete old copies. The safe zip can be stored on your NAS.

## Messages and problems
| What you see | What to do |
|---|---|
| `old -> new` | A name that was changed. |
| `Saved ..._safe.zip` | Finished. An older file with that name is replaced. |
| `Warning: ... too short to patch` | References to that name were not updated. Test that project carefully. |
| `Too many similar names` | Rename one of those files in GarageBand, zip again and rerun. |
| `No such file or directory` | Check the zip's spelling and that it is in the same folder. |
| GarageBand says a file is "not found" | Use your original and note the exact message. |
