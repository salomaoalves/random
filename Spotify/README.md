All functions has a little explanation below them (in its respectively .py file) for more details.

## config.py
File responsible for set spotify functions to configure the access, like to connect with spotify (with or without a user credentials) or get the uri from a given spotify url.
It also saves the playlists of the scripts (`save_playlist`): when you already have a playlist with the same name, it is updated (details and songs replaced), so there is never a second playlist with the same name.

It also explains why a playlist can't be read (`playlist_access`): playlists made by Spotify (editorial, mixes, radios, Daily Mix: their ids start with `37i9dQZF1`) are not given by the Spotify API to apps since Nov/2024, even though they open in the app. To use one, copy its songs to a playlist of yours and pass that link.

## User Cases
Here, there is general functons that can be used - just random ones. The goal here was to feel the lib.
- 1. **all_playlists_info.py:** get the X user playlist and show some information.
- 2. **playlist_tracks_info.py:** get information about the songs in a given user playlist.
- 3. **show_user_top_artist_track.py:** get the top X artist and tracks from 1Year|6Months|4Weeks ago from the config user.
- 4. **get_music_history.py:** list the last 50 tracks played by the config user and save them to `music_history.csv`.

## remove_artist.py
Export every track of a playlist to `musicas.txt` (sorted by artist). The removal of a given artist (`TARGET_ARTIST`) is commented out - uncomment it to remove that artist's tracks.

## random_artist_playlist.py
Take one of the artist lists of `config.py` (`br`, `latina` or `geral`), get 5 random songs from each artist (from its albums and singles) and put them all in a new playlist. Use `--mode` to choose between random songs (`random`, default) or the most recent songs of each artist (`latest`). The playlist name is optional: by default it is `This is ..  br`, `This is ..  latina` or `This is ..` (for the `geral` list); a name passed in the call overrides it. If you already have a playlist with that name, its songs are replaced (it is updated) instead of creating a new one.
```
python random_artist_playlist.py br                            # playlist 'This is ..  br'
python random_artist_playlist.py "Playlist name" br            # 5 songs per artist, private playlist
python random_artist_playlist.py "Playlist name" geral -n 3 --public
python random_artist_playlist.py "Playlist name" latina --mode latest   # the 5 most recent songs of each artist
```

## playlist_genres.py
Given the name (or link) of a public playlist, show which music genres are in it: for each genre, in how many songs it appears (a song has the genres of its artists) and its first 3 songs (in the playlist order). Artists without genre on Spotify are listed at the end.
```
python playlist_genres.py "Rock Brasil"                    # all genres
python playlist_genres.py "Rock Brasil" --top 10           # only the 10 most common
python playlist_genres.py "Rock Brasil" --songs 5          # show 5 songs of each genre (default: 3)
python playlist_genres.py "https://open.spotify.com/playlist/..." --main-artist   # only the main artist of each song
```

## playlist_artists_info.py
Given the link (or name) of a public playlist, show all its artists, in how many songs each one appears and their genres on Spotify (`(no genre)` when Spotify has none).
```
python playlist_artists_info.py "https://open.spotify.com/playlist/..."              # most songs first
python playlist_artists_info.py "https://open.spotify.com/playlist/..." --sort name  # by artist name
python playlist_artists_info.py "Rock Brasil" --main-artist                          # only the main artist of each song
```

## similar_playlist.py
Given the link (or name) of a public playlist, find its most common genres (the genres of its artists) and create a new playlist with songs of these genres, split by how common each genre is in the original playlist. By default, only songs released in the last year are used (`--max-age DAYS` to change it, `0` for no limit), the artists of the original playlist are left out and the new playlist is called `Like <playlist name>`. If you already have a playlist with that name, it is updated (its songs are replaced) instead of creating a new one.
```
python similar_playlist.py "https://open.spotify.com/playlist/..."                  # 50 songs, 5 most common genres
python similar_playlist.py "https://open.spotify.com/playlist/..." -n 30 -g 3 -N "My mix"
python similar_playlist.py "Rock Brasil" --include-artists --public                 # also songs of the playlist's artists
python similar_playlist.py "Rock Brasil" --max-age 90                               # only songs of the last 3 months
```

## playlist_genre_based.py
Create a playlist with new songs (released in the last year) of one or more music genres, separated by comma. The songs are split equally among the genres (50 songs by default) and the playlist is called `New <genres>`. If you already have a playlist with that name, it is updated (its songs are replaced) instead of creating a new one.
```
python playlist_genre_based.py "rock"                          # 50 new rock songs
python playlist_genre_based.py "rock, mpb, samba" -n 30         # 10 new songs of each genre
python playlist_genre_based.py "k-pop" -N "My k-pop" --max-age 90 --public   # only songs of the last 3 months
```
