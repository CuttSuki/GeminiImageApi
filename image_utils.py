import io
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager, nullcontext
from struct import error as StructError

from PIL import Image


class InvalidImageError(ValueError):
    pass


@contextmanager
def open_image(data: bytes) -> Iterator[Image.Image]:
    if not data:
        raise InvalidImageError("Request body is empty. Send raw image bytes.")

    with io.BytesIO(data) as stream, ExitStack() as images:
        try:
            # Verify container integrity before reopening to decode the pixels.
            with Image.open(stream) as candidate:
                candidate.verify()
            stream.seek(0)
            image = images.enter_context(Image.open(stream))
            image.load()
        except (
            OSError, ValueError, SyntaxError, EOFError, StructError,
            Image.DecompressionBombError,
        ) as error:
            raise InvalidImageError("Could not decode the body as an image.") from error
        yield image


@contextmanager
def open_rgb_image(data: bytes) -> Iterator[tuple[Image.Image, str | None]]:
    with open_image(data) as image:
        rgb = nullcontext(image) if image.mode == "RGB" else image.convert("RGB")
        with rgb as normalized:
            yield normalized, image.format
