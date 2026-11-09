using UnityEngine;

/// <summary>Hafıza M7: Daire 11. Oyuncu mutfağa girince kapı arkasından usulca kapanır ve kilitlenir;
/// geride kalan bina ışıkları söner (URP nesne başına 8 ışık sınırı mutfağı karartmasın).</summary>
public class Daire11Giris : MonoBehaviour
{
    [SerializeField] private ItmeKapi door;
    [SerializeField] private Transform player;
    [SerializeField] private float kitchenZ = 28.0f;          // mutfak başı (Unity z)
    [SerializeField] private AudioClip closeSound;
    [SerializeField] private Transform soundAt;               // kapı menteşesi
    [SerializeField] private Light[] keepLights;

    private bool closed;

    public bool Closed => closed;

    private void Update()
    {
        if (closed || player == null || player.position.z < kitchenZ || player.position.y < 2f) return;
        closed = true;
        if (door != null)
        {
            door.SlamShut();
            if (closeSound != null) AudioSource.PlayClipAtPoint(closeSound, soundAt != null ? soundAt.position : player.position, 0.25f);
        }
        foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.None))
            if (l.type != LightType.Directional && System.Array.IndexOf(keepLights, l) < 0) l.enabled = false;
    }
}
