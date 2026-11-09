using System;
using System.Collections;
using UnityEngine;

/// <summary>Daire 11: kahvaltı anısı bitince bulunan kardeş izlerine göre son seçilir.
/// Yeterli iz yoksa (kötü son) sabah söner, pencerenin ardı geceye döner, tur sayısı artar ve oyun dış sokak
/// prologundan yeniden başlar; bulunan izler kalır. Yeterliyse OnGoodEnding (iyi son buna bağlanır).</summary>
public class SonKarari : MonoBehaviour
{
    [SerializeField] private KahvaltiAnisi memory;
    [SerializeField] private int needed = 4;
    [SerializeField] private Light[] morningLights;
    [SerializeField] private Renderer sky;                     // pencerenin ardındaki gök
    [SerializeField] private Color nightSky = new Color(0.03f, 0.04f, 0.08f);
    [SerializeField] private float waitBefore = 3f;
    [SerializeField] private float fadeSeconds = 4f;
    [SerializeField] private string loopScene = "Prolog";

    public event Action OnGoodEnding;
    public bool Decided { get; private set; }
    public bool Good { get; private set; }

    private void OnEnable() { if (memory != null) memory.OnDone += Decide; }
    private void OnDisable() { if (memory != null) memory.OnDone -= Decide; }

    private void Decide()
    {
        if (Decided) return;
        Decided = true;
        Good = DinkSave.TraceCount >= needed;
        if (Good) OnGoodEnding?.Invoke();
        else StartCoroutine(BadEnding());
    }

    private IEnumerator BadEnding()
    {
        yield return new WaitForSeconds(waitBefore);
        var start = new float[morningLights != null ? morningLights.Length : 0];
        for (int i = 0; i < start.Length; i++) if (morningLights[i] != null) start[i] = morningLights[i].intensity;
        Material m = sky != null ? sky.material : null;
        Color from = m != null ? m.GetColor("_BaseColor") : Color.black;
        for (float t = 0f; t < 1f; t += Time.deltaTime / fadeSeconds)
        {
            float e = t * t * (3f - 2f * t);
            for (int i = 0; i < start.Length; i++) if (morningLights[i] != null) morningLights[i].intensity = start[i] * (1f - e);
            if (m != null) m.SetColor("_BaseColor", Color.Lerp(from, nightSky, e));
            yield return null;
        }
        yield return new WaitForSeconds(1.5f);
        DinkLoop.Increment();
        DinkSave.ClearProgress();
        StartCoroutine(SceneDoorTrigger.FadeAndLoad(loopScene, 1.5f));
    }
}
