import os
from textwrap import fill
import wget

BASE_DIRECTORY = os.getcwd()


def enter_absolute_directory(directory: str):
    try:
        os.chdir(directory)
    except:
        print("Failure changing directory. Quitting.")
        print("Current directory: " + os.getcwd())
        print("Attempted directory change: " + directory)
        quit()


enter_absolute_directory(BASE_DIRECTORY)

def grab_from_file(filename: str):
    file = open(filename)
    data_str = file.readlines()
    file.close()
    data = [line.split('---') for line in data_str]
    return data

# Get to the directory ./[artist]/[album], making the directories if they don't exist yet
def enter_album_directory(artist: str, album: str):
    directories = [artist, album]
    old_directory = BASE_DIRECTORY
    for i in range(0, 2):
        print(old_directory, os.getcwd())
        for filename in os.listdir():
            if filename == directories[i]:
                print("in")
                enter_absolute_directory(os.getcwd() + "/" + filename)
                break
        if old_directory == os.getcwd():
            print("Continuing with {}/{}.".format(old_directory, directories[i]))
            os.mkdir(directories[i])
            old_directory = os.getcwd() + "/" + directories[i]
            enter_absolute_directory(old_directory)
        old_directory = os.getcwd()
    print("Current Directory: {}".format(os.getcwd()))


def collect_files(image_url: str, youtube_url: str):
    wget.download(image_url)
    cover_image_old = os.listdir()[0]
    if cover_image_old.find(".") == -1:
        cover_image_old += ".jpg"
    extension = cover_image_old[cover_image_old.find("."):]
    os.rename(os.listdir()[0], "cover" + extension)
    os.system("yt-dlp -o \"%(playlist_index)d---%(title)s.m4a\" -f m4a \"{}\"".format(youtube_url))


def convert_m4a_to_mp3():
    tracks = [[file, file.split("---")] for file in os.listdir() if file.find(".m4a") != -1]
    for track in tracks:
        position = int(track[1][0])
        song_name = track[1][1][:-4]
        query = "ffmpeg -i \"{}\" \"{}.mp3\"".format(track[0], str(position) + " " + song_name)
        os.system(query)


def grab_metadata() -> [[str, [str]]]:
    return [[file, file.split(" ", 1)] for file in os.listdir() if file.find(".mp3") != -1]


def add_metadata_to_tracks(tracks, artist, album, year, genre):
    print(tracks)
    for track in tracks:
        filename = track[0]
        position = int(track[1][0])
        song_name = track[1][1][:-4]
        query = "AtomicParsley \"{}\" --title \"{}\" --tracknum \"{}\" --artist \"{}\" --album \"{}\" --year \"{}\" --albumArtist \"{}\" --genre \"{}\"\
            ".format(filename.strip(), song_name, position, artist, album, year, artist, genre)
        os.system(query)


def clean_folder():
    for filename in os.listdir():
        if filename.find(".m4a") == -1:
            continue
        print(filename)
        os.remove(filename)

def fill_from_user_input():
    url = input("Youtube URL to album: ")
    artist = input("Artist: ")
    album = input("Album: ")
    year = input("Year: ")
    genre = input("Genre: ")
    image = input("URL to coverart: ")
    enter_album_directory(artist, album)
    collect_files(image, url)
    tracks = grab_metadata()
    add_metadata_to_tracks(tracks, artist, album, year, genre)
    clean_folder()


def fill_from_file():
    albums = grab_from_file("songs.txt")
    for album_data in albums:
        enter_absolute_directory(BASE_DIRECTORY)
        url = album_data[0].strip()
        artist = album_data[1].strip()
        album = album_data[2].strip()
        year = album_data[3].strip()
        genre = album_data[4].strip()
        image_url = album_data[5].strip()
        enter_album_directory(artist, album)
        collect_files(image_url, url)
        convert_m4a_to_mp3()
        tracks = grab_metadata()
        add_metadata_to_tracks(tracks, artist, album, year, genre)
        clean_folder()


def main():
    fill_from_file()


if __name__ == "__main__":
    main()
