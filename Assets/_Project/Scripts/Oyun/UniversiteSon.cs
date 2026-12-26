using System.Collections;
using UnityEngine;
using UnityEngine.UI;

/// <summary>İyi sonun son sahnesi: sisli bir sabah, üniversite kapısı, sabit kamera. Siyahtan açılır, bir süre
/// izlenir, kararır ve ana menüye döner. Etkileşim yok.</summary>
public class UniversiteSon : MonoBehaviour
{
    [SerializeField] private float fadeIn = 4f;
    [SerializeField] private float hold = 14f;
    [SerializeField] private float fadeOut = 3f;

    private Image black;

    public float Elapsed { get; private set; }

    private IEnumerator Start()
    {
        Cursor.lockState = CursorLockMode.Locked; Cursor.visible = false;
        var go = new GameObject("Universite_Karartma");
        var canvas = go.AddComponent<Canvas>();
        canvas.renderMode = RenderMode.ScreenSpaceOverlay; canvas.sortingOrder = 950;
        black = new GameObject("Siyah").AddComponent<Image>();
        black.transform.SetParent(go.transform, false);
        black.rectTransform.anchorMin = Vector2.zero; black.rectTransform.anchorMax = Vector2.one;
        black.rectTransform.offsetMin = Vector2.zero; black.rectTransform.offsetMax = Vector2.zero;
        black.raycastTarget = false; black.color = Color.black;

        yield return new WaitForSeconds(1f);
        yield return Fade(1f, 0f, fadeIn);
        yield return new WaitForSeconds(hold);
        yield return Fade(0f, 1f, fadeOut);
        yield return new WaitForSeconds(1.5f);
        DinkSave.ClearProgress();
        DinkScenes.LoadMainMenu();
    }

    private void Update() => Elapsed += Time.deltaTime;

    private IEnumerator Fade(float from, float to, float sec)
    {
        for (float t = 0f; t < 1f; t += Time.deltaTime / sec) { black.color = new Color(0f, 0f, 0f, Mathf.Lerp(from, to, t)); yield return null; }
        black.color = new Color(0f, 0f, 0f, to);
    }
}
