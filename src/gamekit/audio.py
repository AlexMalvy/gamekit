import pygame


class Audio:
    def __init__(self):
        # Player-chosen volumes, multiplied with each track's / sound's own base volume
        self.music_volume: float = 1.0
        self.sfx_volume: float = 1.0

        self.track_base_volume: float = 1.0
        self.sound_base_volumes: dict[pygame.Sound, float] = {}

    def register(self, sound: pygame.Sound, base_volume: float) -> None:
        """Remember a sound's own volume so the player's sfx volume can be applied on top of it."""
        self.sound_base_volumes[sound] = base_volume
        sound.set_volume(base_volume * self.sfx_volume)

    def set_track_base_volume(self, track_base_volume: float) -> None:
        """Set the volume of the music track being played, before the player's music volume is applied on top."""
        self.track_base_volume = track_base_volume
        self.apply_music_volume()

    def set_music_volume(self, music_volume: float) -> None:
        """Set the player's music volume, applied on top of every track's base volume."""
        self.music_volume = music_volume
        self.apply_music_volume()

    def set_sfx_volume(self, sfx_volume: float) -> None:
        """Set the player's sound effects volume, applied on top of every sound's base volume."""
        self.sfx_volume = sfx_volume
        for sound, base_volume in self.sound_base_volumes.items():
            sound.set_volume(base_volume * sfx_volume)

    def apply_music_volume(self) -> None:
        # No mixer without an audio device: the volume is kept, there's just nothing to apply it to
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(self.track_base_volume * self.music_volume)
