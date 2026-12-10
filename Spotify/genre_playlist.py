import argparse, random, sys, os
raiz = os.path.dirname(os.path.abspath(__file__))
sys.path.append(raiz)
import config
from similar_playlist import search_genre_tracks


def create_genre_playlist(genres, playlist_name=None, total_songs=50, public=False, max_age_days=365):
    '''Create a playlist with TOTAL_SONGS new songs (released in the last MAX_AGE_DAYS days; 0: no limit)
        of the given GENRES (a list, or a string with the genres separated by comma), split equally among them
        PLAYLIST_NAME: default is 'New <genres>'
    '''

    if isinstance(genres, str):
        genres = genres.split(",")
    genres = list(dict.fromkeys(genre.strip().lower() for genre in genres if genre.strip())) # no empty or repeated
    if not genres:
        print("No genre given. Playlist not created.")
        return None

    # split the songs equally among the genres (the first ones get the remainder)
    base, remainder = divmod(total_songs, len(genres))
    amounts = {genre: base + (i < remainder) for i, genre in enumerate(genres)}

    sp = config.connect("playlist-modify-public playlist-modify-private")
    print(f"Getting {total_songs} new songs of the genres: {', '.join(genres)}...")
    track_uris = []
    for genre, amount in amounts.items():
        if not amount:
            continue
        tracks = [uri for uri in search_genre_tracks(sp, genre, amount, set(), set(), max_age_days) if uri not in track_uris]
        print(f"   + {len(tracks)} songs of {genre}")
        track_uris.extend(tracks)

    if not track_uris:
        print("No songs were found. Playlist not created.")
        return None
    random.shuffle(track_uris)

    playlist_name = playlist_name or f"New {', '.join(genres)}"
    # POST /me/playlists and /playlists/{id}/items: endpoints of the Feb/2026 Spotify API
    new_playlist = sp._post("me/playlists", payload={
        "name": playlist_name,
        "public": public,
        "description": f"New songs of the genres: {', '.join(genres)}"})
    for i in range(0, len(track_uris), 100): # spotify allow to add only 100 per time
        sp._post(f"playlists/{new_playlist['id']}/items", payload={"uris": track_uris[i:i+100]})

    print(f"\nPlaylist '{playlist_name}' created with {len(track_uris)} songs: {new_playlist['external_urls']['spotify']}")
    return new_playlist


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create a playlist with new songs of one or more music genres")
    parser.add_argument("genres", help="music genres, separated by comma (e.g. \"rock, mpb\")")
    parser.add_argument("-N", "--name", default=None, help="name of the new playlist (default: 'New <genres>')")
    parser.add_argument("-n", "--songs", type=int, default=50, help="number of songs of the new playlist (default: 50)")
    parser.add_argument("--public", action="store_true", help="create a public playlist (default: private)")
    parser.add_argument("-a", "--max-age", type=int, default=365, help="only songs released in the last MAX_AGE days; 0 for no limit (default: 365)")
    args = parser.parse_args()

    create_genre_playlist(args.genres, args.name, args.songs, args.public, args.max_age)
