using System;
using System.Collections;
using UnityEngine;
using UnityEngine.UI;

/// <summary>Daire 11 iyi son (kanon §00 Sonlar, yalnız ima): anı tek karede kesilir, karanlık ve sessizlik;
/// karanlıkta tek boğuk ses (kayıt varsa), uzun sessizlik; saat yeniden tıklar ve görüntü açıldığında aynı mutfak
/// gecedir, saat 23:43'tür. Beden/kan gösterilmez. Bitince OnFinished (sonraki sahne); dinleyen yoksa ana menü.</summary>
public class IyiSon : MonoBehaviour
{
    [SerializeField] private SonKarari decision;
    [SerializeField] private Transform player;
    [SerializeField] private Light[] morningLights;
    [SerializeField] private Renderer sky;
    [SerializeField] private Color nightSky = new Color(0.02f, 0.025f, 0.05f);
    [SerializeField] private Renderer clock;
    [SerializeField] private Texture2D nightClock;            // 23:43
    [SerializeField] private Light nightLight;                // sokak lambasından sızan soğuk ışık
    [SerializeField] private Light nightFill;                 // içeride soluk dolgu: oda ve saat okunur kalsın
    [SerializeField] private AudioClip fall;                  // boğuk tek ses (gerçek kayıt; yoksa sessiz)
    [SerializeField] private AudioClip tick;                  // saat tıkırtısı (gerçek kayıt; yoksa sessiz)
    [SerializeField] private Vector3 lookFrom = new Vector3(19.6f, 2.92f, 29.4f);
    [SerializeField] private float watchSeconds = 3f;
    [SerializeField] private string nextScene = "Universite";  // büyümüş kardeşin sahnesi

    public event Action OnFinished;
    public bool Running { get; private set; }

    private Image black;

    private void OnEnable() { if (decision != null) decision.OnGoodEnding += Begin; }
    private void OnDisable() { if (decision != null) decision.OnGoodEnding -= Begin; }
    private void Begin() { if (!Running) StartCoroutine(Run()); }

    private IEnumerator Run()
    {
        Running = true;
        yield return new WaitForSeconds(watchSeconds);
        PlayerControls.SetEnabled(false);

        // liderlik tablosu iyi sona varış süresini ölçer (kötü sonda süre işlemeye devam eder)
        if (LeaderboardManager.instance != null && LeaderboardManager.instance.IsTimerRunning)
            LeaderboardManager.instance.StopTimerAndSaveScore();

        // tek karede kesme: görüntü ve bütün sesler
        SetBlack(1f);
        float volume = AudioListener.volume;              // oyuncunun ana ses ayarı; geri verilir
        AudioListener.volume = 0f;
        foreach (var l in morningLights) if (l != null) l.enabled = false;
        if (sky != null) sky.material.SetColor("_BaseColor", nightSky);
        if (clock != null && nightClock != null) { var m = clock.material; m.SetTexture("_BaseMap", nightClock); }
        if (nightLight != null) nightLight.enabled = true;
        if (nightFill != null) nightFill.enabled = true;
        // oyuncu saate bakar
        var cc = player.GetComponent<CharacterController>();
        if (cc != null) cc.enabled = false;
        player.SetPositionAndRotation(lookFrom, Quaternion.LookRotation(Vector3.left));
        if (cc != null) cc.enabled = true;
        var walker = player.GetComponent<PlayerWalker>();
        if (walker != null) walker.ResetPitch();

        yield return new WaitForSeconds(1.6f);
        AudioListener.volume = volume;
        if (fall != null) Play2D(fall, 0.55f);
        yield return new WaitForSeconds(4.5f);                // uzun sessizlik

        AudioSource ticking = null;
        if (tick != null) { ticking = Play2D(tick, 0.35f); ticking.loop = true; }
        yield return Fade(1f, 0f, 3.5f);
        yield return new WaitForSeconds(6f);
        yield return Fade(0f, 1f, 2.5f);
        if (ticking != null) ticking.Stop();
        yield return new WaitForSeconds(1.5f);

        if (OnFinished != null) OnFinished.Invoke();
        else if (Application.CanStreamedLevelBeLoaded(nextScene))
            UnityEngine.SceneManagement.SceneManager.LoadScene(nextScene);     // ekran zaten siyah
        else
        {
            DinkSave.ClearProgress();
            DinkScenes.LoadMainMenu();
        }
    }

    private AudioSource Play2D(AudioClip c, float vol)
    {
        var g = new GameObject("IyiSonSes");
        var s = g.AddComponent<AudioSource>();
        s.clip = c; s.volume = vol; s.spatialBlend = 0f; s.Play();
        if (!s.loop) Destroy(g, c.length + 0.2f);
        return s;
    }

    private void SetBlack(float a)
    {
        if (black == null)
        {
            var go = new GameObject("IyiSon_Karartma");
            var canvas = go.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 950;
            var img = new GameObject("Siyah").AddComponent<Image>();
            img.transform.SetParent(go.transform, false);
            img.rectTransform.anchorMin = Vector2.zero; img.rectTransform.anchorMax = Vector2.one;
            img.rectTransform.offsetMin = Vector2.zero; img.rectTransform.offsetMax = Vector2.zero;
            img.raycastTarget = false;
            black = img;
        }
        black.color = new Color(0f, 0f, 0f, a);
    }

    private IEnumerator Fade(float from, float to, float sec)
    {
        for (float t = 0f; t < 1f; t += Time.deltaTime / sec) { SetBlack(Mathf.Lerp(from, to, t)); yield return null; }
        SetBlack(to);
    }
}
