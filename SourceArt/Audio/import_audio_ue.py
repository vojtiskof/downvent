import os
import unreal


def main():
    audio_dir = os.path.dirname(os.path.abspath(__file__))
    dest = "/Game/Dropper/Audio"
    wav_files = sorted(f for f in os.listdir(audio_dir) if f.lower().endswith(".wav"))

    tasks = []
    for fname in wav_files:
        t = unreal.AssetImportTask()
        t.filename = os.path.join(audio_dir, fname)
        t.destination_path = dest
        t.destination_name = os.path.splitext(fname)[0]
        t.automated = True
        t.replace_existing = True
        t.save = True
        tasks.append(t)

    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)

    loop_names = {"SW_8bit_MusicShaft", "SW_8bit_MusicSafeZone"}
    for t in tasks:
        asset_path = f"{dest}/{t.destination_name}"
        asset = unreal.EditorAssetLibrary.load_asset(asset_path)
        if asset:
            is_loop = t.destination_name in loop_names
            asset.set_editor_property("looping", is_loop)
            asset.set_editor_property("volume", 0.60 if is_loop else 0.75)
            unreal.EditorAssetLibrary.save_loaded_asset(asset)
            unreal.log(f"Imported and saved {asset_path} (looping={is_loop})")
        else:
            unreal.log_error(f"Failed to load imported audio {asset_path}")


if __name__ == "__main__":
    main()
