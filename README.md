# PATAPON 1+2 REPLAY па-беларуску

Поўны аматарскі пераклад **[PATAPON 1+2 REPLAY](https://store.steampowered.com/app/2383200/)** на беларускую мову (клясычны правапіс, тарашкевіца). Перакладзеныя абедзьве гульні і агульнае мэню: размовы, выгукі ў баі, місіі, падказкі, рэчы, рарэпоны, маскі, мапа сьвету, налады і надпісы на малюнках (≈4 200 радкоў). Барабан гучыць па-нашаму: ПАТА ПАТА ПАТА ПОН!

Для загалоўкаў намаляваны ўласны шрыфт з ламанымі літарамі: у шрыфтах гульні кірыліцы няма.

**Аўтар перакладу:** mashninski · Telegram: [t.me/mashninski](https://t.me/mashninski)

**Вэрсія перакладу:** 1.0 · **Гульня:** зборка Steam 21020115, Windows

<br>

### Як усталяваць

1. Спампуй **Patapon12Replay_Belarusian_v1.0.zip** з [апошняга рэлізу](https://github.com/mashninski/Patapon12Replay-belarusizatar/releases/latest) і распакуй цалкам у любую папку.
2. Зачыні гульню і двойчы пстрыкні `Install.bat`. Усталёўшчык сам знойдзе гульню ў Steam. Калі не знойдзе, спытае папку з `PATAPON12_REPLAY.exe`.
3. Запускай гульню праз Steam, як звычайна.

**Першы запуск даўжэйшы на хвіліну-дзьве і патрабуе інтэрнэту:** загрузчык BepInEx рыхтуе свае файлы і спампоўвае бібліятэкі Unity з `unity.bepinex.dev`.

Беларуская займае месца ангельскай. Калі ў гульні абраная іншая мова, выберы ў наладах беларускую.

<br>

### Што зьмяняецца ў папцы гульні

Дадаюцца `winhttp.dll`, `doorstop_config.ini`, `.doorstop_version`, папкі `dotnet` і `BepInEx`. Файлы гульні не перапісваюцца: пераклад падстаўляецца ў памяці. Захаваньні застаюцца прыдатныя і без перакладу.

<br>

### Калі нешта ня так

- **SmartScreen ці антывірус папярэджвае пра скрыпты або `winhttp.dll`.** Гэта загрузчык BepInEx, на яго часам ілжыва рэагуюць антывірусы. `patch.ps1` можна прачытаць у Нататніку.
- **«Доступ забаронены».** Запусьці `Install.bat` ад імя адміністратара.
- **Пераклад зьнік або пасьля абнаўленьня частка тэксту па-ангельску.** Запусьці `Install.bat` яшчэ раз; новыя радкі дадасьць наступная вэрсія.
- **Steam Deck / Linux.** Не правяралася.

**Выдаліць:** `Uninstall.bat` з гэтага ж архіву. Захаваньні не чапаюцца.

<br>

### Вядомыя абмежаваньні

- Лягатыпы, прававыя тэксты, тытры і выгукі, намаляваныя ў відэа, засталіся як у арыгінале.
- Поўнага праходжаньня гульняў з перакладам не было. Памылкі пішы ў Issues: месца ў гульні, цытата, па магчымасьці скрыншот.

<br>

### Па-расейску / In English

<details>
<summary>Как установить</summary>

Распакуйте архив целиком, закройте игру, дважды щёлкните `Install.bat` и запускайте игру через Steam. Первый запуск на минуту-две дольше и требует интернета. Белорусский занимает место английского: если выбран другой язык, переключите в настройках. Файлы игры и сохранения не меняются. Удаление: `Uninstall.bat`. Только Windows.
</details>

<details>
<summary>How to install</summary>

Extract the whole archive, close the game, double-click `Install.bat` and start the game from Steam. The first start takes a minute or two longer and needs internet. Belarusian takes the place of English: if the game uses another language, switch in the options. Game files and saves are not changed. Uninstall: `Uninstall.bat`. Windows only.
</details>

<br>

### Пра праект

Пераклад зроблены з ангельскай (са зьверкай зь японскім арыгіналам) з дапамогай ШІ Claude (Anthropic), двойчы вычытаны, словы зьвераныя са слоўнікам і корпусам. Тэрміналёгія абапіраецца на «[Дапаможнік для перакладчыкаў фэнтэзі](https://docs.google.com/document/d/1UXVF6uktrqd1EcK4CvzN9iXP7y7oxuxtvQg0EbRbygg/)» (вэрсія 0.5, CC BY-SA 4.0). Правапіс: «Беларускі клясычны правапіс. Збор правілаў» (2005).

Плагін для BepInEx 6 падстаўляе тэкст паводле хэшу арыгінальнага радка. Тэкстаў, шрыфтоў і малюнкаў гульні тут няма. У рэпазыторыі: `plugin/` — зыходны код плагіна (C#) і пераклад (`plugin/data/strings.tsv`: хэш → радок), `installer/` — усталёўшчык, `fonts/` — шрыфты і скрыпты, якія малююць літары.

<details>
<summary>Зборка плагіна</summary>

Патрэбныя .NET SDK і гульня з усталяваным перакладам, хоць раз запушчаная (загрузчык стварае папку `BepInEx\interop`):

```
dotnet build plugin/PataponBelarusian.csproj -c Release -p:BepInExDir="<папка гульні>\BepInEx"
```
</details>

**Гэты пераклад будзе выдалены на першую ж просьбу выдаўца. / This translation will be removed at the publisher's first request.**

<br>

### Ліцэнзіі

Пераклад: CC BY-SA 4.0, код: MIT, шрыфты: SIL OFL 1.1 ([LICENSE.md](LICENSE.md)). У архіве: BepInEx, Unity Doorstop (LGPL-2.1), Il2CppInterop (LGPL-3.0), .NET, HarmonyX, MonoMod, Mono.Cecil, Cpp2IL ды іншыя (гл. `LICENSES.txt`).

"Patapon" is a trademark of Sony Interactive Entertainment. This is an unofficial fan work, not affiliated with or endorsed by the rights holders. Патрэбная ўласная копія гульні.
