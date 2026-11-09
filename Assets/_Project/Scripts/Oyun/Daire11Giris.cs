using System.Collections;
using UnityEngine;
using UnityEngine.UI;

/// <summary>Hafıza M7-M8: Daire 11. Oyuncu mutfağa girince kapı arkasından usulca kapanır ve kilitlenir;
/// geride kalan bina ışıkları söner (URP nesne başına 8 ışık sınırı mutfağı karartmasın).
/// M8: kapalı kapıya içeriden yürüyen oyuncu kapıyı açar ama kendini yine koridorda, mutfağa bakarken bulur.</summary>
public class Daire11Giris : MonoBehaviour
{
    [SerializeField] private ItmeKapi door;
    [SerializeField] private Transform player;
    [SerializeField] private float kitchenZ = 28.0f;          // mutfak başı (Unity z)
    [SerializeField] private AudioClip closeSound;
    [SerializeField] private AudioClip openSound;
    [SerializeField] private Transform soundAt;               // kapı menteşesi
    [SerializeField] private Light[] keepLights;
    [SerializeField] private Vector3 doorInside = new Vector3(20.0f, 0f, 25.75f);   // kapının iç yüzü (y yok sayılır)
    [SerializeField] private float doorRadius = 0.75f;
    [SerializeField] private Vector3 returnPoint = new Vector3(20.0f, 2.92f, 27.2f); // koridorda, mutfağa bakarak

    private bool closed, looping;
    private Image black;

    public bool Closed => closed;
    public int Returns { get; private set; }

    private void Update()
    {
        if (player == null || player.position.y < 2f) return;
        if (!closed)
        {
            if (player.position.z < kitchenZ) return;
            closed = true;
            if (door != null) door.SlamShut();
            Play(closeSound, 0.25f);
            foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.None))
                if (l.type != LightType.Directional && System.Array.IndexOf(keepLights, l) < 0) l.enabled = false;
            return;
        }
        if (looping || Time.timeScale == 0f || PauseService.IsPaused) return;
        var d = player.position - doorInside; d.y = 0f;
        if (d.magnitude <= doorRadius) StartCoroutine(SameRoom());
    }

    // Kapı açılır; ardında yine aynı koridor ve mutfak vardır
    private IEnumerator SameRoom()
    {
        looping = true;
        PlayerControls.SetEnabled(false);
        Play(openSound, 0.5f);
        yield return Fade(0f, 1f, 0.35f);
        var cc = player.GetComponent<CharacterController>();
        if (cc != null) cc.enabled = false;
        player.SetPositionAndRotation(returnPoint, Quaternion.LookRotation(Vector3.forward));
        if (cc != null) cc.enabled = true;
        Physics.SyncTransforms();
        var walker = player.GetComponent<PlayerWalker>();
        if (walker != null) walker.ResetPitch();
        yield return new WaitForSeconds(0.6f);
        Play(closeSound, 0.2f);
        yield return Fade(1f, 0f, 0.7f);
        Returns++;
        PlayerControls.SetEnabled(true);
        looping = false;
    }

    private void Play(AudioClip c, float vol)
    {
        if (c != null) AudioSource.PlayClipAtPoint(c, soundAt != null ? soundAt.position : player.position, vol);
    }

    private IEnumerator Fade(float from, float to, float sec)
    {
        if (black == null)
        {
            var go = new GameObject("Daire11_Karartma");
            var canvas = go.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 900;
            var img = new GameObject("Siyah").AddComponent<Image>();
            img.transform.SetParent(go.transform, false);
            img.rectTransform.anchorMin = Vector2.zero; img.rectTransform.anchorMax = Vector2.one;
            img.rectTransform.offsetMin = Vector2.zero; img.rectTransform.offsetMax = Vector2.zero;
            img.raycastTarget = false;
            black = img;
        }
        for (float t = 0f; t < 1f; t += Time.deltaTime / sec)
        {
            black.color = new Color(0f, 0f, 0f, Mathf.Lerp(from, to, t));
            yield return null;
        }
        black.color = new Color(0f, 0f, 0f, to);
    }
}
