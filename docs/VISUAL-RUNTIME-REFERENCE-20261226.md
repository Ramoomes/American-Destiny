# Runtime reference — EU4 1.37.5

Measured local DDS and GUI samples from owner diagnostic evidence.

- Vanilla mission_assemble_an_army DDS: 59x63, 32-bit uncompressed RGB+alpha (masks R 0x00FF0000, G 0x0000FF00, B 0x000000FF, A 0xFF000000), mipmap count field 0, 14996 bytes. Vanilla ACCUSATION_eventPicture: 512x132, DXT1/BC1, mipmap count field 0, 33920 bytes. These are measured samples, not every sprite. GUI mission_icon position x22 y20, frame/locked/complete separate, rewards separate, small shield GFX_shield_small. Event picture position x30 y81. No independent per-mission mini-art requirement established.

Preserve masters. Experimental 64x64 / 512x256 BC3 not confirmed for game display. Test a 59x63 uncompressed 32-bit alpha mission and 512x132 BC1 event on disposable pilot. Event master 2:1 is not the measured visible profile 3.88:1; recompose/crop with intent, preserve originals and verify in-game before batch conversion. Existing frame and shield UI are separate. No new mass generation required for sizes alone.
