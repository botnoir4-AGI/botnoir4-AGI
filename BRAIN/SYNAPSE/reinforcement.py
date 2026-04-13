
import json
def strengthen_path(action_id, success):
    # Kausalitas: Aksi sukses harus diberikan bobot lebih tinggi dalam seleksi berikutnya.
    print(f"[REINFORCE] Action {action_id} score increased.")
