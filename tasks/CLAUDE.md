Tutaj utrzymujemy zadania jako pliki md. Zadania ulozone priorytetami dostępne są w prioritized.md

Kazde zadanie ma yaml preamble z odnośnikiem do "adr" albo do "ui_principle", ktore ma zostać poprawione. 

Jesli dodajesz zadanie do `tasks/todo`, ustal jego priorytet w `prioritized.csv`. Ten plik jest prostym plikiem csv z jedna kolumna: task_name, odpowiadajaca nazwie pliku.

Jesli zadanie jest wykonane, przenies je do `tasks/done` 
Wtedy zostaje do niego dodana sekcja Review, gdzie opisane sa ostateczne wyniki review.

# Priority principles 
`prioritized.csv` musi byc up to date po kazdym merge'u.
* Data sensitivity - sensitive data is kept on the browser side when sensitive mode is on
* Data persistence bugs - data/comments etc is not persisted
* UI usability - some UI features don't work
* other UI principles, as described in REVIEW_UI.md