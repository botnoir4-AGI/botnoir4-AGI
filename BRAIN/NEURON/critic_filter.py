
def validate_action(action_type, success_rate):
    # Logika Finalitas: Hanya izinkan aksi dengan probabilitas sukses > 0.4
    return True if success_rate > 0.4 else False
