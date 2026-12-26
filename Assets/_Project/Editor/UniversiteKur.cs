using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>İyi sonun son sahnesini (Universite.unity) baştan kurar: model, Prolog dokulu malzemeler,
/// sabah ışığı, sis, sabit kamera, son akışı; sahneyi build listesine ekler.</summary>
public static class UniversiteKur
{
    const string SahneYol = "Assets/_Project/Scenes/Universite.unity";
    const string Model = "Assets/_Project/Models/Universite/Universite.fbx";
    const string MatKlasor = "Assets/_Project/Materials/Universite";
    const string Tex = "Assets/_Project/Textures/Prolog/";

    [MenuItem("Dink/Universite Sahnesini Kur")]
    public static void Kur()
    {
        if (EditorApplication.isPlaying) { Debug.LogError("Play modundan çık."); return; }
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        if (!AssetDatabase.IsValidFolder(MatKlasor)) AssetDatabase.CreateFolder("Assets/_Project/Materials", "Universite");
        var sahne = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

        var mats = new Dictionary<string, Material>
        {
            { "M_Uni_Zemin", Mat("Zemin", "gravel_concrete_03", new Color(0.45f, 0.5f, 0.42f), 0.1f) },
            { "M_Uni_Yol", Mat("Yol", "asphalt_01", new Color(0.8f, 0.8f, 0.8f), 0.15f) },
            { "M_Uni_Tas", Mat("Tas", "medieval_blocks_06", new Color(0.85f, 0.83f, 0.8f), 0.1f) },
            { "M_Uni_Bina", Mat("Bina", "painted_plaster_wall", new Color(0.8f, 0.78f, 0.74f), 0.1f) },
            { "M_Uni_Demir", Mat("Demir", null, new Color(0.08f, 0.08f, 0.09f), 0.45f) },
            { "M_Uni_Cam", Mat("Cam", null, new Color(0.22f, 0.26f, 0.3f), 0.85f) },
            { "M_Uni_Govde", Mat("Govde", null, new Color(0.16f, 0.12f, 0.09f), 0.05f) },
            { "M_Uni_Tac", Mat("Tac", null, new Color(0.18f, 0.24f, 0.16f), 0.05f) },
        };
        var fbx = AssetDatabase.LoadAssetAtPath<GameObject>(Model);
        var kok = (GameObject)PrefabUtility.InstantiatePrefab(fbx, sahne);
        kok.transform.SetPositionAndRotation(Vector3.zero, Quaternion.Euler(0f, 180f, 0f));
        foreach (var r in kok.GetComponentsInChildren<MeshRenderer>(true))
        {
            var ms = r.sharedMaterials;
            for (int i = 0; i < ms.Length; i++)
                if (ms[i] != null && mats.TryGetValue(ms[i].name.Split(' ')[0], out var m)) ms[i] = m;
            r.sharedMaterials = ms;
        }
        // FBX rot (0,180,0) ile Blender (x,y,z) -> Unity (-x, z, -y) olur; kamerayı buna göre kur
        var kam = new GameObject("Kamera").AddComponent<Camera>();
        kam.tag = "MainCamera";
        kam.transform.SetPositionAndRotation(new Vector3(0f, 1.6f, 0f), Quaternion.Euler(4f, 180f, 0f));
        kam.fieldOfView = 50f; kam.nearClipPlane = 0.05f; kam.farClipPlane = 200f;
        kam.clearFlags = CameraClearFlags.SolidColor;
        var sis = new Color(0.74f, 0.77f, 0.8f);
        kam.backgroundColor = sis;
        kam.gameObject.AddComponent<AudioListener>();
        var ucd = kam.gameObject.AddComponent<UnityEngine.Rendering.Universal.UniversalAdditionalCameraData>();
        ucd.renderPostProcessing = true;

        var gunes = new GameObject("Sabah_Gunes").AddComponent<Light>();
        gunes.type = LightType.Directional; gunes.intensity = 1.1f; gunes.color = new Color(1f, 0.93f, 0.84f);
        gunes.shadows = LightShadows.Soft;
        gunes.transform.rotation = Quaternion.Euler(22f, 150f, 0f);

        var post = new GameObject("PostProcess").AddComponent<Volume>();
        post.isGlobal = true;
        post.sharedProfile = AssetDatabase.LoadAssetAtPath<VolumeProfile>("Assets/_Project/Scenes/GirisKati/LobiPost.asset");

        new GameObject("UniversiteSon").AddComponent<UniversiteSon>();

        RenderSettings.fog = true; RenderSettings.fogMode = FogMode.ExponentialSquared;
        RenderSettings.fogDensity = 0.028f; RenderSettings.fogColor = sis;
        RenderSettings.skybox = null;
        RenderSettings.ambientMode = AmbientMode.Trilight;
        RenderSettings.ambientSkyColor = new Color(0.7f, 0.73f, 0.78f);
        RenderSettings.ambientEquatorColor = new Color(0.6f, 0.62f, 0.64f);
        RenderSettings.ambientGroundColor = new Color(0.35f, 0.36f, 0.34f);
        RenderSettings.reflectionIntensity = 0.5f;

        EditorSceneManager.SaveScene(sahne, SahneYol);
        var liste = EditorBuildSettings.scenes.ToList();
        if (!liste.Any(s => s.path == SahneYol))
        {
            liste.Add(new EditorBuildSettingsScene(SahneYol, true));
            EditorBuildSettings.scenes = liste.ToArray();
        }
        Debug.Log("Universite sahnesi kuruldu.");
    }

    static Material Mat(string ad, string doku, Color renk, float parlak)
    {
        string yol = $"{MatKlasor}/U_{ad}.mat";
        var m = AssetDatabase.LoadAssetAtPath<Material>(yol);
        if (m == null) { m = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(m, yol); }
        m.SetColor("_BaseColor", renk);
        m.SetFloat("_Smoothness", parlak);
        if (doku != null)
        {
            m.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>(Tex + doku + "_Diff.jpg"));
            var nor = AssetDatabase.LoadAssetAtPath<Texture2D>(Tex + doku + "_Nor.jpg");
            if (nor != null) { m.SetTexture("_BumpMap", nor); m.EnableKeyword("_NORMALMAP"); }
        }
        EditorUtility.SetDirty(m);
        return m;
    }
}
