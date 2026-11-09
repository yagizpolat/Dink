using System;
using System.Collections;
using UnityEngine;

/// <summary>Hafıza M9: Daire 11 mutfağı. Kapı arkadan kapandıktan sonra oyuncu sabah masasına yaklaşınca
/// kısa bir sessizlik olur, boş sandalyeden tek bir cümle duyulur (altyazılı), pencere ışığı bir an kabarır.
/// Oyunda yalnız bu cümle seslendirilir. Bittiğinde OnDone (son sahne buna bağlanır).</summary>
public class KahvaltiAnisi : MonoBehaviour
{
    [SerializeField] private Daire11Giris entry;
    [SerializeField] private Transform player;
    [SerializeField] private Vector3 table = new Vector3(20.1f, 0f, 29.4f);
    [SerializeField] private float radius = 1.7f;
    [SerializeField] private float delay = 2.0f;
    [SerializeField] private AudioClip voice;
    [SerializeField] private Vector3 voiceAt = new Vector3(19.1f, 3.7f, 29.4f);      // batıdaki boş sandalye
    [SerializeField] private float volume = 0.8f;
    [SerializeField] private Light sun;
    [SerializeField] private float swell = 1.5f;

    public event Action OnDone;
    public bool Played { get; private set; }

    private void Update()
    {
        if (Played || entry == null || !entry.Closed || player == null) return;
        if (Time.timeScale == 0f || PauseService.IsPaused) return;
        var d = player.position - table; d.y = 0f;
        if (d.magnitude <= radius) StartCoroutine(Run());
    }

    private IEnumerator Run()
    {
        Played = true;
        yield return new WaitForSeconds(delay);
        float b = sun != null ? sun.intensity : 0f;
        if (voice != null)
        {
            var g = new GameObject("KahvaltiSesi");
            g.transform.position = voiceAt;
            var s = g.AddComponent<AudioSource>();
            s.clip = voice; s.volume = volume; s.spatialBlend = 0.85f;
            s.minDistance = 1.5f; s.maxDistance = 12f; s.rolloffMode = AudioRolloffMode.Linear;
            s.Play();
            Destroy(g, voice.length + 0.2f);
        }
        ScreenHint.Show(DinkLang.T("Brother, come home early.", "Abi, erken gel.", "Bruder, komm früh nach Hause.",
            "Grand frère, rentre tôt.", "Hermano, vuelve temprano.", "Mano, volta cedo.",
            "Братик, приходи пораньше.", "哥，早点回来。", "お兄ちゃん、早く帰ってきてね。", "오빠, 일찍 와."));
        float len = voice != null ? voice.length : 2.5f;
        for (float t = 0f; t < 1f; t += Time.deltaTime / (len + 1.5f))
        {
            if (sun != null) sun.intensity = b * (1f + (swell - 1f) * Mathf.Sin(t * Mathf.PI));
            yield return null;
        }
        if (sun != null) sun.intensity = b;
        OnDone?.Invoke();
    }
}
