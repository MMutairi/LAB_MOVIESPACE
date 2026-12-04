import re
from urllib.parse import parse_qs, urlsplit


def get_trailer_data(url):

    if not url:
        return None

    url = url.strip()

    try:
        parsed_url = urlsplit(url)
        hostname = parsed_url.hostname or ""

    except ValueError:
        return None

    if (
        parsed_url.scheme != "https"
        or not hostname
        or parsed_url.username is not None
        or parsed_url.password is not None
    ):
        return None

    video_id = None

    if hostname in (
        "youtube.com",
        "www.youtube.com",
        "m.youtube.com",
        "youtu.be",
        "www.youtube-nocookie.com",
    ):

        path_parts = parsed_url.path.strip("/").split("/")

        if hostname == "youtu.be":

            video_id = path_parts[0]

        elif parsed_url.path == "/watch":

            video_id = parse_qs(
                parsed_url.query
            ).get("v", [""])[0]

        elif (
            len(path_parts) == 2
            and path_parts[0] in ("embed", "shorts")
        ):

            video_id = path_parts[1]

        if video_id and re.fullmatch(
            r"[A-Za-z0-9_-]{11}",
            video_id,
        ):

            return {
                "type": "youtube",
                "url": (
                    "https://www.youtube-nocookie.com/embed/"
                    + video_id
                ),
                "original_url": url,
            }


    if hostname in (
        "vimeo.com",
        "www.vimeo.com",
        "player.vimeo.com",
    ):

        match = re.fullmatch(
            r"/(?:video/)?(\d+)/?",
            parsed_url.path,
        )

        if match:

            return {
                "type": "vimeo",
                "url": (
                    "https://player.vimeo.com/video/"
                    + match.group(1)
                ),
                "original_url": url,
            }


    if parsed_url.path.lower().endswith(".mp4"):

        return {
            "type": "mp4",
            "url": url,
            "original_url": url,
        }


    return {
        "type": "external",
        "url": url,
        "original_url": url,
    }