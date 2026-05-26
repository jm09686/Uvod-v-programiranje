import csv
import os
import requests
import re

###############################################################################
# Najprej definirajmo nekaj pomožnih orodij za pridobivanje podatkov s spleta.
###############################################################################

# definirajte URL glavne strani bolhe za oglase z mačkami
cats_frontpage_url = 'http://www.bolha.com/zivali/male-zivali/macke/'
# mapa, v katero bomo shranili podatke
cat_directory = 'podatki'
# ime datoteke v katero bomo shranili glavno stran
frontpage_filename = 'macke.html'
# ime CSV datoteke v katero bomo shranili podatke
csv_filename = 'macke.csv'


def download_url_to_string(url):
    """Funkcija kot argument sprejme niz in poskusi vrniti vsebino te spletne
    strani kot niz. V primeru, da med izvajanje pride do napake vrne None.
    """
    try:
        # del kode, ki morda sproži napako
        headers = {"User-agent": "Chrome/148.0.7778.168"}
        # da smo dobili to številko pri Chromu smo šli na settings (zgoraj desno so tri pikice) in about Chrome
        page_content = requests.get(url, headers = headers)
    except requests.exceptions.RequestException:
        # koda, ki se izvede pri napaki
        # dovolj je če izpišemo opozorilo in prekinemo izvajanje funkcije
        print("Spletna stran ni dosegljiva")
        return None
    # nadaljujemo s kodo če ni prišlo do napake
    return page_content.text


def save_string_to_file(text, directory, filename):
    """Funkcija zapiše vrednost parametra "text" v novo ustvarjeno datoteko
    locirano v "directory"/"filename", ali povozi obstoječo. V primeru, da je
    niz "directory" prazen datoteko ustvari v trenutni mapi.
    """
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, filename)
    with open(path, 'w', encoding='utf-8') as file_out:
        file_out.write(text)
    return None


# Definirajte funkcijo, ki prenese glavno stran in jo shrani v datoteko.


def save_frontpage(page, directory, filename):
    """Funkcija shrani vsebino spletne strani na naslovu "page" v datoteko
    "directory"/"filename"."""
    page_content = download_url_to_string(page)
    save_string_to_file(page_content, directory, filename)


###############################################################################
# Po pridobitvi podatkov jih želimo obdelati.
###############################################################################


def read_file_to_string(directory, filename):
    """Funkcija vrne celotno vsebino datoteke "directory"/"filename" kot niz."""
    # prebrati je treba podatke - prekopirali smo funkcijo od prej in jo odprli za branje, namest file_put smo napisali file_in in namest. write je .read
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, filename)
    with open(path, 'r', encoding='utf-8') as file_in:
        text = file_in.read()
    return text


# Definirajte funkcijo, ki sprejme niz, ki predstavlja vsebino spletne strani,
# in ga razdeli na dele, kjer vsak del predstavlja en oglas. To storite s
# pomočjo regularnih izrazov, ki označujejo začetek in konec posameznega
# oglasa. Funkcija naj vrne seznam nizov.


def page_to_ads(page_content):
    """Funkcija poišče posamezne oglase, ki se nahajajo v spletni strani in
    vrne seznam oglasov."""
    # pogledaš datoteko s čim so ločeni oglasi, da jih potem ločimo, pri nas je značka article
    return re.findall(r'<article class="entity-body cf">(.*?)</article>', page_content, flags = re.DOTALL)
    # DOTALL omogoča iskanje po vseh vrsticah
    # dodaten ? je še da se konča pri prvi pojavitvi articla (torej na drugem articlu)
    # * gre pa poljubno dolgo


# Definirajte funkcijo, ki sprejme niz, ki predstavlja oglas, in izlušči
# podatke o imenu, lokaciji, datumu objave in ceni v oglasu.


def get_dict_from_ad_block(block):
    """Funkcija iz niza za posamezen oglasni blok izlušči podatke o imenu, ceni
    in opisu ter vrne slovar, ki vsebuje ustrezne podatke."""
    ime = re.search(r'<h3 class="entity-title"><a .*?>(.*)</a></h3>', block)
    lokacija = re.search(r'Lokacija: </span>(.*)<br />', block)
    datum = re.search(r' pubdate="pubdate">(.*)\.</time>', block)
    cena = re.search(r'<strong class="price price--hrk">(.*)</strong>', block, flags = re.DOTALL)
    if ime == None or lokacija == None or datum == None or cena == None:
        return None
    else:
        if 'Cena po dogovoru' in cena.group(1):
            cena = 'Cena po dogovoru'
        else:
            cena = re.search(r'(\d+)&nbsp;<span class="currency">(.*)</span>', cena.group(1))
            cena = cena.group(1) + " " + cena.group(2)
        # group(1) je (\d+) group(2) je (.*)
        return {"ime": ime.group(1), "lokacija": lokacija.group(1), "datum": datum.group(1), "cena": cena}
    # za ceno ni group(1) ker smo že pri if stavku naredili group
# dodali smo slovar
# (.*) nam da to kar iščemo
# dodamo .group da damo vse te podatke v nize


# Definirajte funkcijo, ki sprejme ime in lokacijo datoteke, ki vsebuje
# besedilo spletne strani, in vrne seznam slovarjev, ki vsebujejo podatke o
# vseh oglasih strani.


def ads_from_file(filename, directory):
    """Funkcija prebere podatke v datoteki "directory"/"filename" in jih
    pretvori (razčleni) v pripadajoč seznam slovarjev za vsak oglas posebej."""
    page_content = read_file_to_string(directory, filename)
    blocks = page_to_ads(page_content)
    ads = [get_dict_from_ad_block(block) for block in blocks]
    return [ad for ad in ads if ad != None]
# kakšni oglasi niso popolni, zato dobimo None, teh se znebimo


###############################################################################
# Obdelane podatke želimo sedaj shraniti.
###############################################################################

# zdaj moramo shraniti datoteko še v csv in poimenovati stolpce, vrstice...
def write_csv(fieldnames, rows, directory, filename):
    """
    Funkcija v csv datoteko podano s parametroma "directory"/"filename" zapiše
    vrednosti v parametru "rows" pripadajoče ključem podanim v "fieldnames"
    """
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, filename)
    with open(path, 'w', encoding='utf-8', newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    return 


# Definirajte funkcijo, ki sprejme neprazen seznam slovarjev, ki predstavljajo
# podatke iz oglasa mačke, in zapiše vse podatke v csv datoteko. Imena za
# stolpce [fieldnames] pridobite iz slovarjev.


def write_cat_ads_to_csv(ads, directory, filename):
    """Funkcija vse podatke iz parametra "ads" zapiše v csv datoteko podano s
    parametroma "directory"/"filename". Funkcija predpostavi, da so ključi vseh
    slovarjev parametra ads enaki in je seznam ads neprazen."""
    # Stavek assert preveri da zahteva velja
    # Če drži se program normalno izvaja, drugače pa sproži napako
    # Prednost je v tem, da ga lahko pod določenimi pogoji izklopimo v
    # produkcijskem okolju
    assert ads and (all(j.keys() == ads[0].keys() for j in ads))
    fieldnames = list(ads[0].keys())
    write_csv(fieldnames, ads, directory, filename)
# assert pomeni nekakšno preverjanje, trdimo da je nekaj izpolnjeno, če ni nam javi
# tu trdim, da je seznam definirani in da imajo vsi iste ključe


# Celoten program poženemo v glavni funkciji

def main(redownload=True, reparse=True):
    """Funkcija izvede celoten del pridobivanja podatkov:
    1. Oglase prenese iz bolhe
    2. Lokalno html datoteko pretvori v lepšo predstavitev podatkov
    3. Podatke shrani v csv datoteko
    """
    # Najprej v lokalno datoteko shranimo glavno stran
    # save_string_to_file(cats_frontpage_url, cat_directory, frontpage_filename)
    if redownload:
        save_frontpage(cats_frontpage_url, cat_directory, frontpage_filename)

    # Iz lokalne (html) datoteke preberemo podatke
    if reparse:
        ads = ads_from_file(frontpage_filename, cat_directory)
        write_cat_ads_to_csv(ads, cat_directory, csv_filename)

    # reparse pomeni, če želimo na novo izluščiti ven podatke iz datoteke

    # Podatke preberemo v lepšo obliko (seznam slovarjev)
    # ads = ads_from_file(frontpage_filename, cat_directory)
    # print(ads)

    # Podatke shranimo v csv datoteko
    write_cat_ads_to_csv(ads, cat_directory, csv_filename)
    # Dodatno: S pomočjo parametrov funkcije main omogoči nadzor, ali se
    # celotna spletna stran ob vsakem zagon prenese (četudi že obstaja)
    # in enako za pretvorbo



if __name__ == '__main__':
    main(False)

# ko pričakujemo, da se bo nalogo večkrat uporabljalo se zaščitimo z if reparse in if redownload na koncu
# lahko tudi  importam datoteko kam drugam
# dali smo False, da ne pobiramo podatkov spet