# Дополнительные задачи из практических презентаций

Восемь программ дополняют [решения заданий платформы](lessons-20-28.md). Каждый блок Python запускается отдельно. Примеры используют стандартный ввод и вывод.

## 21. Режим и аутентификация для списка конфигураций

Первая строка содержит число конфигураций. В следующих строках указаны режим и признак аутентификации. Выведите для каждой строки `BEST`, если указаны `GCM YES`, `WEAK` для любого `ECB` и `REVIEW` во всех остальных случаях. [Практическая презентация, слайды 8–9](https://platforma-fa.ru/user/course/1460/20098/105926)

```python
for _ in range(int(input())):
    mode, auth = input().split()
    if mode == "ECB":
        print("WEAK")
    elif mode == "GCM" and auth == "YES":
        print("BEST")
    else:
        print("REVIEW")
```

**Ввод**

```text
4
GCM YES
ECB YES
CBC YES
GCM NO
```

**Вывод**

```text
BEST
WEAK
REVIEW
REVIEW
```

## 21. Число блоков и длина шифротекста CBC

Введите длину сообщения в байтах. Блок AES вмещает 16 байтов. С дополнением PKCS#7 даже сообщение длиной 0 или 16 байтов получает целый блок дополнения. Выведите число блоков и длину шифротекста без IV. [Практическая презентация, слайды 10–11](https://platforma-fa.ru/user/course/1460/20098/105926)

```python
length = int(input())
block_size = 16
blocks = length // block_size + 1
print(blocks, blocks * block_size)
```

**Ввод**

```text
32
```

**Вывод**

```text
3 48
```

## 23. Контрольная сумма события

После числа записей идут пары «имя события и целая контрольная сумма». Для каждой записи сложите коды символов имени и возьмите остаток по модулю 256. При совпадении выведите `OK`, иначе `TAMPERED`. Эта учебная сумма позволяет проверить вычисление, но любой участник может пересчитать её после изменения записи. [Практическая презентация, слайды 10–11](https://platforma-fa.ru/user/course/1460/20102/105929)

```python
for _ in range(int(input())):
    event, received = input().split()
    expected = sum(ord(char) for char in event) % 256
    print("OK" if expected == int(received) else "TAMPERED")
```

**Ввод**

```text
3
login 527
logout 100
logout 154
```

**Вывод**

```text
TAMPERED
TAMPERED
OK
```

У слова `logout` сумма кодов равна 666, остаток при делении на 256 равен 154. Поэтому строка `logout 100` получает `TAMPERED`; на слайде 10 для этой строки указан `OK`.

## 25. Оценка каждой записи о пароле

После количества записей идут тройки `login algo salt`. Для MD5 и SHA1 вывести `WEAK` при любом значении соли. Для прочих алгоритмов маркер `NONE` даёт `MEDIUM`, любая другая соль — `GOOD`. По правилам задачи выводится только оценка. [Практическая презентация, слайды 10–11](https://platforma-fa.ru/user/course/1460/20105/105930)

```python
for _ in range(int(input())):
    login, algorithm, salt = input().split()
    if algorithm in {"MD5", "SHA1"}:
        print("WEAK")
    elif salt == "NONE":
        print("MEDIUM")
    else:
        print("GOOD")
```

**Ввод**

```text
3
alice bcrypt abc123
bob SHA1 xyz
ivan SHA256 NONE
```

**Вывод**

```text
GOOD
WEAK
MEDIUM
```

## 25. Есть ли в строке соль

Программа получает одну строку. Для пустой строки выведите `NO SALT`, для непустой — `SALTED`. В этой задаче «пустая» означает длину 0. [Практическая презентация, слайд 12](https://platforma-fa.ru/user/course/1460/20105/105930)

```python
salt = input()
print("SALTED" if salt else "NO SALT")
```

**Ввод** — одна пустая строка (нажмите Enter).

**Вывод**

```text
NO SALT
```

## 25. Классификация имени алгоритма

По одному названию алгоритма выведите `WEAK` для `MD5` и `SHA1`. В остальных случаях ответ `CHECK` означает, что требуется дополнительная проверка. [Практическая презентация, слайд 13](https://platforma-fa.ru/user/course/1460/20105/105930)

```python
algorithm = input()
print("WEAK" if algorithm in {"MD5", "SHA1"} else "CHECK")
```

**Ввод**

```text
SHA1
```

**Вывод**

```text
WEAK
```

## 27. Цепочка с перечислением проблемных сертификатов

Считайте количество сертификатов, затем пары «имя и статус». При всех статусах `VALID` выведите `TRUSTED`. Иначе выведите в одной строке `UNTRUSTED` и имена всех проблемных сертификатов в исходном порядке. [Практическая презентация, слайды 8–9](https://platforma-fa.ru/user/course/1460/20114/105931)

```python
invalid_names = []
for _ in range(int(input())):
    name, status = input().split()
    if status != "VALID":
        invalid_names.append(name)

if invalid_names:
    print("UNTRUSTED", *invalid_names)
else:
    print("TRUSTED")
```

**Ввод**

```text
3
root VALID
intermediate EXPIRED
site REVOKED
```

**Вывод**

```text
UNTRUSTED intermediate site
```

## 27. Проверка нескольких подписанных документов

После числа документов каждая строка задаёт имя документа, статус сертификата и статус подписи. Выведите имя и `OK` только для пары `VALID VERIFIED`, в остальных случаях — имя и `FAIL`. [Практическая презентация, слайды 10–11](https://platforma-fa.ru/user/course/1460/20114/105931)

```python
for _ in range(int(input())):
    document, certificate, signature = input().split()
    verified = certificate == "VALID" and signature == "VERIFIED"
    print(document, "OK" if verified else "FAIL")
```

**Ввод**

```text
3
contract VALID VERIFIED
report EXPIRED VERIFIED
invoice VALID INVALID
```

**Вывод**

```text
contract OK
report FAIL
invoice FAIL
```

## 25. Что показывает пример с несолёным MD5

На слайдах 8–9 занятия 25 разбирают риск словарного подбора при утечке быстрых несолёных хешей. Защитный вывод — хранить верификаторы паролей с индивидуальной случайной солью и применять специализированную функцию с настраиваемой стоимостью, например Argon2id.
