using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

/// <summary>Mutfak masasına notu ve okuma sekansını kurar; tekrar çalışınca eskisini siler.</summary>
public static class MutfakNotKur
{
    const string TexYol = "Assets/_Project/Textures/HafizaMarket/HM_MutfakNot_Renk.png";
    const string MatYol = "Assets/_Project/Materials/HafizaMarket/HM_MutfakNot.mat";

    [MenuItem("Dink/Mutfak Notunu Kur")]
    static void Menu()
    {
        var kok = GameObject.Find("DepoKapi");
        if (kok == null) { Debug.LogError("DepoKapi yok: HafizaMarket sahnesini aç."); return; }
        Kur(kok);
        EditorSceneManager.MarkSceneDirty(kok.scene);
    }

    public static void Kur(GameObject kok)
    {
        foreach (var eskiG in kok.GetComponents<PencereGecis>()) Object.DestroyImmediate(eskiG);
        foreach (var ad in new[] { "Mutfak_Not", "Mutfak_Not_Hedef", "Pencere_Hedef", "Sokak_Lamba", "Sokak_Dolgu", "Sokak_YanikPencere", "Sokak_PencereIsik" })
        {
            var t = kok.transform.Find(ad);
            if (t != null) Object.DestroyImmediate(t.gameObject);
        }
        foreach (var eski in kok.GetComponents<MutfakNot>())
        {
            var es = new SerializedObject(eski).FindProperty("note").objectReferenceValue;
            if (es != null) Object.DestroyImmediate(es);
            Object.DestroyImmediate(eski);
        }

        var ti = (TextureImporter)AssetImporter.GetAtPath(TexYol);
        ti.textureCompression = TextureImporterCompression.Uncompressed;
        ti.filterMode = FilterMode.Trilinear; ti.anisoLevel = 8; ti.mipMapBias = -1f;
        ti.SaveAndReimport();

        var m = AssetDatabase.LoadAssetAtPath<Material>(MatYol);
        if (m == null)
        {
            m = new Material(Shader.Find("Universal Render Pipeline/Lit"));
            AssetDatabase.CreateAsset(m, MatYol);
        }
        m.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>(TexYol));
        m.SetFloat("_Smoothness", 0.08f);
        EditorUtility.SetDirty(m);

        var not = GameObject.CreatePrimitive(PrimitiveType.Quad);
        not.name = "Mutfak_Not";
        Object.DestroyImmediate(not.GetComponent<Collider>());
        not.transform.SetParent(kok.transform, false);
        not.transform.position = new Vector3(26.72f, 1.252f, 7.2f);
        not.transform.rotation = Quaternion.Euler(90f, -83f, 0f);
        not.transform.localScale = new Vector3(0.21f, 0.21f, 1f);
        not.GetComponent<MeshRenderer>().sharedMaterial = m;

        var hedef = new GameObject("Mutfak_Not_Hedef");
        hedef.transform.SetParent(kok.transform, false);
        hedef.transform.position = new Vector3(26.72f, 1.28f, 7.2f);
        var hc = hedef.AddComponent<BoxCollider>();
        hc.isTrigger = true; hc.size = new Vector3(0.32f, 0.08f, 0.32f);
        hedef.AddComponent<InteractionTarget>().Configure(InteractionTarget.Verb.Read, 1.8f);

        var k = kok.AddComponent<SinifKagit>();
        var so = new SerializedObject(k);
        so.FindProperty("paper").objectReferenceValue = not.transform;
        so.FindProperty("target").objectReferenceValue = hc;
        so.FindProperty("showHint").boolValue = false;
        so.FindProperty("holdOffset").vector3Value = new Vector3(0f, -0.01f, 0.27f);
        so.FindProperty("rustle").objectReferenceValue = AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/_Project/Audio/HafizaMarket/KagitHisirti.wav");
        so.ApplyModifiedPropertiesWithoutUndo();

        var n = kok.AddComponent<MutfakNot>();
        var sn = new SerializedObject(n);
        sn.FindProperty("note").objectReferenceValue = k;
        sn.FindProperty("whisper").objectReferenceValue = AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/_Project/Audio/Zeynep/Brother_Whisper_A.mp3");
        var lamba = GameObject.Find("Mutfak_Isigi");
        if (lamba != null) sn.FindProperty("lamp").objectReferenceValue = lamba.GetComponent<Light>();
        sn.ApplyModifiedPropertiesWithoutUndo();

        // M3: pencere geçişi ve sokak ışığı
        var ph = new GameObject("Pencere_Hedef");
        ph.transform.SetParent(kok.transform, false);
        ph.transform.position = new Vector3(26.05f, 1.5f, 9.55f);
        var pc = ph.AddComponent<BoxCollider>();
        pc.isTrigger = true; pc.size = new Vector3(1.2f, 1.1f, 0.3f);
        ph.AddComponent<InteractionTarget>().Configure(InteractionTarget.Verb.Press, 1.7f);
        var pg = kok.AddComponent<PencereGecis>();
        var sg = new SerializedObject(pg);
        sg.FindProperty("note").objectReferenceValue = n;
        sg.FindProperty("target").objectReferenceValue = pc;
        var oy = GameObject.Find("Oyuncu");
        if (oy != null) sg.FindProperty("player").objectReferenceValue = oy.transform;
        sg.ApplyModifiedPropertiesWithoutUndo();

        var l1 = new GameObject("Sokak_Lamba").AddComponent<Light>();
        l1.transform.SetParent(kok.transform, false);
        l1.transform.SetPositionAndRotation(new Vector3(23f, 4.4f, 16.85f), Quaternion.Euler(90f, 0f, 0f));
        l1.type = LightType.Spot; l1.spotAngle = 150f; l1.range = 20f; l1.intensity = 60f;
        l1.color = new Color(1f, 0.72f, 0.42f); l1.shadows = LightShadows.Soft;
        var l2 = new GameObject("Sokak_Dolgu").AddComponent<Light>();
        l2.transform.SetParent(kok.transform, false);
        l2.transform.position = new Vector3(25f, 3f, 13.5f);
        l2.type = LightType.Point; l2.range = 16f; l2.intensity = 30f;
        l2.color = new Color(0.55f, 0.65f, 0.85f); l2.shadows = LightShadows.None;
        var kl = new SerializedObject(pg); var kp = kl.FindProperty("keepLights"); kp.arraySize = 3;
        kp.GetArrayElementAtIndex(0).objectReferenceValue = l1; kp.GetArrayElementAtIndex(1).objectReferenceValue = l2;
        // karşı cephede tek yanan pencere: kat 1, kapının üstündeki sıra
        var ym = AssetDatabase.LoadAssetAtPath<Material>("Assets/_Project/Materials/HafizaMarket/HM_Sokak_YanikPencere.mat");
        if (ym == null)
        {
            ym = new Material(Shader.Find("Universal Render Pipeline/Unlit"));
            AssetDatabase.CreateAsset(ym, "Assets/_Project/Materials/HafizaMarket/HM_Sokak_YanikPencere.mat");
        }
        ym.SetColor("_BaseColor", new Color(1f, 0.68f, 0.34f));
        EditorUtility.SetDirty(ym);
        var yp = GameObject.CreatePrimitive(PrimitiveType.Quad);
        yp.name = "Sokak_YanikPencere";
        Object.DestroyImmediate(yp.GetComponent<Collider>());
        yp.transform.SetParent(kok.transform, false);
        yp.transform.SetPositionAndRotation(new Vector3(25.4f, 3.6f, 18.94f), Quaternion.Euler(0f, 0f, 0f));
        yp.transform.localScale = new Vector3(0.96f, 1.16f, 1f);
        yp.GetComponent<MeshRenderer>().sharedMaterial = ym;
        var l3 = new GameObject("Sokak_PencereIsik").AddComponent<Light>();
        l3.transform.SetParent(kok.transform, false);
        l3.transform.position = new Vector3(25.4f, 3.6f, 18.5f);
        l3.type = LightType.Point; l3.range = 5f; l3.intensity = 3f; l3.color = new Color(1f, 0.68f, 0.34f); l3.shadows = LightShadows.None;
        kl.FindProperty("keepLights").GetArrayElementAtIndex(2).objectReferenceValue = l3;
        kl.ApplyModifiedPropertiesWithoutUndo();
        KurGiris(kok);
        KurDaire11(kok);
        KurIzTelefon(kok);
        KurIzDugme(kok);
        KurIzOkulKagidi(kok);
        KurIzYildiz(kok);
        KurIzCikolata(kok);
    }

    /// <summary>M5: apartman giriş kapısı (kilitli, menteşeli kanat), ardındaki hol ışığı ve zil paneli.</summary>
    static void KurGiris(GameObject kok)
    {
        foreach (var ad in new[] { "SokakKapi_Mentese", "SokakKapi", "Zil_Panel", "Zil_Hedef", "Hol_Isigi", "D11_Numara", "Sahanlik_Isigi" })
        {
            var t = kok.transform.Find(ad);
            if (t != null) Object.DestroyImmediate(t.gameObject);
        }
        foreach (var z in kok.GetComponents<ZilPaneli>()) Object.DestroyImmediate(z);

        var km = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/_Project/Models/HafizaMarket/HafizaSokakKapi.fbx");
        if (km == null) { Debug.LogWarning("HafizaSokakKapi.fbx yok: Blender aktarımını çalıştır."); return; }
        var mentese = new GameObject("SokakKapi_Mentese").transform;      // Blender (19.2, 19.1, 0.12)
        mentese.SetParent(kok.transform, false);
        mentese.SetPositionAndRotation(new Vector3(19.2f, 0.12f, 19.1f), Quaternion.Euler(0f, 180f, 0f));
        var kg = (GameObject)PrefabUtility.InstantiatePrefab(km, kok.scene);
        kg.transform.SetParent(mentese, false); kg.transform.localPosition = Vector3.zero; kg.transform.localRotation = Quaternion.identity;
        foreach (var r in kg.GetComponentsInChildren<MeshRenderer>(true))
        {
            var ms = r.sharedMaterials;
            for (int i = 0; i < ms.Length; i++)
            {
                if (ms[i] == null) continue;
                string ad = ms[i].name.StartsWith("M_") ? ms[i].name.Substring(2) : ms[i].name;
                var hm = AssetDatabase.LoadAssetAtPath<Material>($"Assets/_Project/Materials/HafizaMarket/HM_{ad}.mat");
                if (hm != null) ms[i] = hm;
            }
            r.sharedMaterials = ms;
            r.gameObject.AddComponent<BoxCollider>();
        }

        var hol = new GameObject("Hol_Isigi").AddComponent<Light>();
        hol.transform.SetParent(kok.transform, false);
        hol.transform.position = new Vector3(20.0f, 2.4f, 20.9f);
        hol.type = LightType.Point; hol.range = 4.5f; hol.intensity = 2.5f;
        hol.color = new Color(0.86f, 0.9f, 1f); hol.shadows = LightShadows.Soft;

        var tutucu = new GameObject("SokakKapi");
        tutucu.transform.SetParent(kok.transform, false);
        var ik = tutucu.AddComponent<ItmeKapi>();
        var si = new SerializedObject(ik);
        si.FindProperty("leaf").objectReferenceValue = mentese;
        var oy = GameObject.Find("Oyuncu");
        if (oy != null) si.FindProperty("player").objectReferenceValue = oy.transform;
        si.FindProperty("pushPoint").vector3Value = new Vector3(20.0f, 0f, 18.5f);
        si.FindProperty("openAngle").floatValue = -85f;
        si.FindProperty("startLocked").boolValue = true;
        si.FindProperty("revealLight").objectReferenceValue = hol;
        si.FindProperty("openSound").objectReferenceValue = AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/_Project/Audio/Genel/Audios/Environment/Entrances/Door_Open_2.wav");
        si.ApplyModifiedPropertiesWithoutUndo();

        // zil paneli: Prolog'daki apartmanın etiketleri (aynı bina)
        const string zilYol = "Assets/_Project/Materials/HafizaMarket/HM_Sokak_Zil.mat";
        var zm = AssetDatabase.LoadAssetAtPath<Material>(zilYol);
        if (zm == null) { zm = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(zm, zilYol); }
        var zt = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/_Project/Textures/Prolog/ZilEtiketleri.png");
        zm.SetTexture("_BaseMap", zt);
        zm.SetFloat("_Smoothness", 0.2f);
        zm.EnableKeyword("_EMISSION");
        zm.SetTexture("_EmissionMap", zt);
        zm.SetColor("_EmissionColor", new Color(0.12f, 0.11f, 0.09f));
        zm.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None;
        EditorUtility.SetDirty(zm);
        var zp = GameObject.CreatePrimitive(PrimitiveType.Quad);
        zp.name = "Zil_Panel";
        Object.DestroyImmediate(zp.GetComponent<Collider>());
        zp.transform.SetParent(kok.transform, false);
        zp.transform.SetPositionAndRotation(new Vector3(21.3f, 1.4f, 18.965f), Quaternion.identity);
        zp.transform.localScale = new Vector3(0.34f, 0.64f, 1f);
        zp.GetComponent<MeshRenderer>().sharedMaterial = zm;

        var zh = new GameObject("Zil_Hedef");
        zh.transform.SetParent(kok.transform, false);
        zh.transform.position = new Vector3(21.3f, 1.4f, 18.92f);
        var zc = zh.AddComponent<BoxCollider>();
        zc.isTrigger = true; zc.size = new Vector3(0.42f, 0.72f, 0.1f);
        zh.AddComponent<InteractionTarget>().Configure(InteractionTarget.Verb.Press, 1.6f);
        var zil = kok.AddComponent<ZilPaneli>();
        var sz = new SerializedObject(zil);
        sz.FindProperty("target").objectReferenceValue = zc;
        sz.FindProperty("door").objectReferenceValue = ik;
        sz.FindProperty("buzz").objectReferenceValue = AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/_Project/Audio/HafizaMarket/BuzdolabiVizilti.wav");
        sz.ApplyModifiedPropertiesWithoutUndo();

        // M6: merdiven üstündeki sahanlık ışığı ve Daire 11 kapısının pirinç numarası
        var sl = new GameObject("Sahanlik_Isigi").AddComponent<Light>();
        sl.transform.SetParent(kok.transform, false);
        sl.transform.position = new Vector3(20.0f, 5.2f, 24.3f);
        sl.type = LightType.Point; sl.range = 5.5f; sl.intensity = 3f;
        sl.color = new Color(1f, 0.84f, 0.62f); sl.shadows = LightShadows.Soft;
        const string numYol = "Assets/_Project/Materials/HafizaMarket/HM_D11_Numara.mat";
        var nm = AssetDatabase.LoadAssetAtPath<Material>(numYol);
        if (nm == null) { nm = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(nm, numYol); }
        nm.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/_Project/Textures/HafizaMarket/HM_D11_Numara_Renk.png"));
        nm.SetFloat("_Metallic", 0.6f); nm.SetFloat("_Smoothness", 0.45f);
        EditorUtility.SetDirty(nm);
        var no = GameObject.CreatePrimitive(PrimitiveType.Quad);
        no.name = "D11_Numara";
        Object.DestroyImmediate(no.GetComponent<Collider>());
        no.transform.SetParent(kok.transform, false);
        no.transform.SetPositionAndRotation(new Vector3(20.0f, 4.42f, 25.14f), Quaternion.identity);
        no.transform.localScale = new Vector3(0.16f, 0.1f, 1f);
        no.GetComponent<MeshRenderer>().sharedMaterial = nm;
    }

    /// <summary>M7: Daire 11 kapısı (açık, itilince açılır), sabah ışığı, 07:40 saati; mutfağa girince kapı kapanır.</summary>
    static void KurDaire11(GameObject kok)
    {
        foreach (var ad in new[] { "D11Kapi_Mentese", "D11Kapi", "D11_Saat", "D11_Sabah", "D11_SabahIsik", "D11_Dolgu" })
        {
            var t = kok.transform.Find(ad);
            if (t != null) Object.DestroyImmediate(t.gameObject);
        }
        foreach (var g in kok.GetComponents<Daire11Giris>()) Object.DestroyImmediate(g);
        foreach (var k in kok.GetComponents<KahvaltiAnisi>()) Object.DestroyImmediate(k);
        foreach (var k in kok.GetComponents<SonKarari>()) Object.DestroyImmediate(k);
        foreach (var k in kok.GetComponents<IyiSon>()) Object.DestroyImmediate(k);
        { var eg = kok.transform.Find("D11_GeceIsigi"); if (eg != null) Object.DestroyImmediate(eg.gameObject); }
        { var eg = kok.transform.Find("D11_GeceDolgu"); if (eg != null) Object.DestroyImmediate(eg.gameObject); }
        var km = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/_Project/Models/HafizaMarket/HafizaD11Kapi.fbx");
        if (km == null) { Debug.LogWarning("HafizaD11Kapi.fbx yok: Blender aktarımını çalıştır."); return; }
        var mentese = new GameObject("D11Kapi_Mentese").transform;        // Blender (19.55, 25.275, 2.84)
        mentese.SetParent(kok.transform, false);
        mentese.SetPositionAndRotation(new Vector3(19.55f, 2.84f, 25.275f), Quaternion.Euler(0f, 180f, 0f));
        var kg = (GameObject)PrefabUtility.InstantiatePrefab(km, kok.scene);
        kg.transform.SetParent(mentese, false); kg.transform.localPosition = Vector3.zero; kg.transform.localRotation = Quaternion.identity;
        foreach (var r in kg.GetComponentsInChildren<MeshRenderer>(true))
        {
            var ms = r.sharedMaterials;
            for (int i = 0; i < ms.Length; i++)
            {
                if (ms[i] == null) continue;
                string ad = ms[i].name.StartsWith("M_") ? ms[i].name.Substring(2) : ms[i].name;
                var hm = AssetDatabase.LoadAssetAtPath<Material>($"Assets/_Project/Materials/HafizaMarket/HM_{ad}.mat");
                if (hm != null) ms[i] = hm;
            }
            r.sharedMaterials = ms;
            r.gameObject.AddComponent<BoxCollider>();
        }
        var oy = GameObject.Find("Oyuncu");
        var tutucu = new GameObject("D11Kapi");
        tutucu.transform.SetParent(kok.transform, false);
        var ik = tutucu.AddComponent<ItmeKapi>();
        var si = new SerializedObject(ik);
        si.FindProperty("leaf").objectReferenceValue = mentese;
        if (oy != null) si.FindProperty("player").objectReferenceValue = oy.transform;
        si.FindProperty("pushPoint").vector3Value = new Vector3(20.0f, 0f, 24.7f);
        si.FindProperty("openAngle").floatValue = -85f;
        si.FindProperty("seconds").floatValue = 1.6f;
        si.FindProperty("openSound").objectReferenceValue = AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/_Project/Audio/Genel/Audios/Environment/Entrances/Door_Open_2.wav");
        si.ApplyModifiedPropertiesWithoutUndo();

        // pencerenin ardı: sabah gökyüzü
        const string gokYol = "Assets/_Project/Materials/HafizaMarket/HM_D11_Sabah.mat";
        var gm = AssetDatabase.LoadAssetAtPath<Material>(gokYol);
        if (gm == null) { gm = new Material(Shader.Find("Universal Render Pipeline/Unlit")); AssetDatabase.CreateAsset(gm, gokYol); }
        gm.SetColor("_BaseColor", new Color(0.86f, 0.91f, 0.98f));
        EditorUtility.SetDirty(gm);
        var gok = GameObject.CreatePrimitive(PrimitiveType.Quad);
        gok.name = "D11_Sabah";
        Object.DestroyImmediate(gok.GetComponent<Collider>());
        gok.transform.SetParent(kok.transform, false);
        gok.transform.SetPositionAndRotation(new Vector3(20.8f, 4.42f, 32.3f), Quaternion.identity);
        gok.transform.localScale = new Vector3(3.2f, 1.9f, 1f);
        gok.GetComponent<MeshRenderer>().sharedMaterial = gm;
        var sabah = new GameObject("D11_SabahIsik").AddComponent<Light>();
        sabah.transform.SetParent(kok.transform, false);
        sabah.transform.SetPositionAndRotation(new Vector3(20.8f, 5.0f, 32.4f), Quaternion.Euler(32f, 180f, 0f));
        sabah.type = LightType.Spot; sabah.spotAngle = 110f; sabah.range = 11f; sabah.intensity = 80f;
        sabah.color = new Color(1f, 0.94f, 0.82f); sabah.shadows = LightShadows.Soft;
        var dolgu = new GameObject("D11_Dolgu").AddComponent<Light>();
        dolgu.transform.SetParent(kok.transform, false);
        dolgu.transform.position = new Vector3(20.5f, 4.3f, 29.4f);
        dolgu.type = LightType.Point; dolgu.range = 9f; dolgu.intensity = 11f;
        dolgu.color = new Color(1f, 0.96f, 0.9f); dolgu.shadows = LightShadows.None;

        // batı duvarında 07:40'ı gösteren saat
        const string saatYol = "Assets/_Project/Materials/HafizaMarket/HM_D11_Saat.mat";
        var sm = AssetDatabase.LoadAssetAtPath<Material>(saatYol);
        if (sm == null) { sm = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(sm, saatYol); }
        var st = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/_Project/Textures/HafizaMarket/HM_D11_Saat_Renk.png");
        sm.SetTexture("_BaseMap", st);
        sm.SetFloat("_AlphaClip", 1f); sm.SetFloat("_Cutoff", 0.5f); sm.EnableKeyword("_ALPHATEST_ON");
        sm.renderQueue = 2450; sm.SetFloat("_Smoothness", 0.35f);
        EditorUtility.SetDirty(sm);
        var saat = GameObject.CreatePrimitive(PrimitiveType.Quad);
        saat.name = "D11_Saat";
        Object.DestroyImmediate(saat.GetComponent<Collider>());
        saat.transform.SetParent(kok.transform, false);
        saat.transform.SetPositionAndRotation(new Vector3(17.51f, 4.65f, 29.4f), Quaternion.Euler(0f, -90f, 0f));
        saat.transform.localScale = new Vector3(0.34f, 0.34f, 1f);
        saat.GetComponent<MeshRenderer>().sharedMaterial = sm;

        var giris = kok.AddComponent<Daire11Giris>();
        var sg = new SerializedObject(giris);
        sg.FindProperty("door").objectReferenceValue = ik;
        if (oy != null) sg.FindProperty("player").objectReferenceValue = oy.transform;
        sg.FindProperty("soundAt").objectReferenceValue = mentese;
        sg.FindProperty("closeSound").objectReferenceValue = AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/_Project/Audio/Genel/Audios/Environment/Entrances/Door_Close_1.wav");
        sg.FindProperty("openSound").objectReferenceValue = AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/_Project/Audio/Genel/Audios/Environment/Entrances/Door_Open_2.wav");
        var kp = sg.FindProperty("keepLights"); kp.arraySize = 2;
        kp.GetArrayElementAtIndex(0).objectReferenceValue = sabah;
        kp.GetArrayElementAtIndex(1).objectReferenceValue = dolgu;
        sg.ApplyModifiedPropertiesWithoutUndo();

        // M9: kahvaltı anısı (boş sandalyeden tek cümle)
        var ka = kok.AddComponent<KahvaltiAnisi>();
        var sk = new SerializedObject(ka);
        sk.FindProperty("entry").objectReferenceValue = giris;
        if (oy != null) sk.FindProperty("player").objectReferenceValue = oy.transform;
        sk.FindProperty("voice").objectReferenceValue = AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/_Project/Audio/Zeynep/ComeHomeEarly_A.mp3");
        sk.FindProperty("sun").objectReferenceValue = sabah;
        sk.ApplyModifiedPropertiesWithoutUndo();

        // Son: iz sayısına göre (kötü son: sabah söner, Prolog'dan döngü)
        var son = kok.AddComponent<SonKarari>();
        var ss = new SerializedObject(son);
        ss.FindProperty("memory").objectReferenceValue = ka;
        var ml = ss.FindProperty("morningLights"); ml.arraySize = 2;
        ml.GetArrayElementAtIndex(0).objectReferenceValue = sabah;
        ml.GetArrayElementAtIndex(1).objectReferenceValue = dolgu;
        ss.FindProperty("sky").objectReferenceValue = gok.GetComponent<MeshRenderer>();
        ss.ApplyModifiedPropertiesWithoutUndo();

        // İyi son: kesme, karanlık, sessizlik; açılınca gece ve saat 23:43
        var gece = new GameObject("D11_GeceIsigi").AddComponent<Light>();
        gece.transform.SetParent(kok.transform, false);
        gece.transform.SetPositionAndRotation(new Vector3(20.8f, 4.6f, 32.2f), Quaternion.Euler(28f, 180f, 0f));
        gece.type = LightType.Spot; gece.spotAngle = 100f; gece.range = 10f; gece.intensity = 9f;
        gece.color = new Color(0.55f, 0.62f, 0.85f); gece.shadows = LightShadows.Soft; gece.enabled = false;
        var iyi = kok.AddComponent<IyiSon>();
        var si2 = new SerializedObject(iyi);
        si2.FindProperty("decision").objectReferenceValue = son;
        if (oy != null) si2.FindProperty("player").objectReferenceValue = oy.transform;
        var ml2 = si2.FindProperty("morningLights"); ml2.arraySize = 2;
        ml2.GetArrayElementAtIndex(0).objectReferenceValue = sabah;
        ml2.GetArrayElementAtIndex(1).objectReferenceValue = dolgu;
        si2.FindProperty("sky").objectReferenceValue = gok.GetComponent<MeshRenderer>();
        si2.FindProperty("clock").objectReferenceValue = saat.GetComponent<MeshRenderer>();
        si2.FindProperty("nightClock").objectReferenceValue = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/_Project/Textures/HafizaMarket/HM_D11_SaatGece_Renk.png");
        si2.FindProperty("nightLight").objectReferenceValue = gece;
        var geceDolgu = new GameObject("D11_GeceDolgu").AddComponent<Light>();
        geceDolgu.transform.SetParent(kok.transform, false);
        geceDolgu.transform.position = new Vector3(19.4f, 4.6f, 30.2f);
        geceDolgu.type = LightType.Point; geceDolgu.range = 5.5f; geceDolgu.intensity = 2.4f;
        geceDolgu.color = new Color(0.6f, 0.66f, 0.85f); geceDolgu.shadows = LightShadows.None; geceDolgu.enabled = false;
        si2.FindProperty("nightFill").objectReferenceValue = geceDolgu;
        si2.ApplyModifiedPropertiesWithoutUndo();
        // Daire11Giris inişte gece ışığını söndürmesin
        var kpG = sg.FindProperty("keepLights"); kpG.arraySize = 3; kpG.GetArrayElementAtIndex(2).objectReferenceValue = gece;
        sg.ApplyModifiedPropertiesWithoutUndo();
    }

    /// <summary>Kardeş izi 4: karşı kaldırımda düşmüş telefon (kilit ekranı yanık, alınabilir; SisterTrace id 4).</summary>
    static void KurIzTelefon(GameObject kok)
    {
        var eski = kok.transform.Find("Iz_Telefon");
        if (eski != null) Object.DestroyImmediate(eski.gameObject);
        const string Mat = "Assets/_Project/Materials/HafizaMarket/";
        var gm = AssetDatabase.LoadAssetAtPath<Material>(Mat + "HM_Iz_TelefonGovde.mat");
        if (gm == null) { gm = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(gm, Mat + "HM_Iz_TelefonGovde.mat"); }
        gm.SetColor("_BaseColor", new Color(0.05f, 0.05f, 0.06f)); gm.SetFloat("_Smoothness", 0.7f); gm.SetFloat("_Metallic", 0.3f);
        EditorUtility.SetDirty(gm);
        var tex = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/_Project/Textures/HafizaMarket/HM_Iz_TelefonEkran.png");
        var em = AssetDatabase.LoadAssetAtPath<Material>(Mat + "HM_Iz_TelefonEkran.mat");
        if (em == null) { em = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(em, Mat + "HM_Iz_TelefonEkran.mat"); }
        em.SetTexture("_BaseMap", tex); em.SetColor("_BaseColor", Color.white); em.SetFloat("_Smoothness", 0.85f);
        em.EnableKeyword("_EMISSION"); em.SetTexture("_EmissionMap", tex); em.SetColor("_EmissionColor", Color.white * 1.1f);
        em.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None;
        EditorUtility.SetDirty(em);

        var kokT = new GameObject("Iz_Telefon");
        kokT.transform.SetParent(kok.transform, false);
        kokT.transform.SetPositionAndRotation(new Vector3(24.6f, 0.125f, 18.55f), Quaternion.Euler(0f, 22f, 0f));
        var bc = kokT.AddComponent<BoxCollider>();
        bc.center = new Vector3(0f, 0.005f, 0f); bc.size = new Vector3(0.09f, 0.03f, 0.17f);
        var govde = GameObject.CreatePrimitive(PrimitiveType.Cube);
        govde.name = "Govde";
        Object.DestroyImmediate(govde.GetComponent<Collider>());
        govde.transform.SetParent(kokT.transform, false);
        govde.transform.localPosition = new Vector3(0f, 0.0045f, 0f);
        govde.transform.localScale = new Vector3(0.075f, 0.009f, 0.155f);
        govde.GetComponent<MeshRenderer>().sharedMaterial = gm;
        var ekran = GameObject.CreatePrimitive(PrimitiveType.Quad);
        ekran.name = "Ekran";
        Object.DestroyImmediate(ekran.GetComponent<Collider>());
        ekran.transform.SetParent(kokT.transform, false);
        ekran.transform.localPosition = new Vector3(0f, 0.0092f, 0f);
        ekran.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
        ekran.transform.localScale = new Vector3(0.068f, 0.145f, 1f);
        var er = ekran.GetComponent<MeshRenderer>();
        er.sharedMaterial = em; er.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        var parilti = new GameObject("EkranIsigi").AddComponent<Light>();
        parilti.transform.SetParent(kokT.transform, false);
        parilti.transform.localPosition = new Vector3(0f, 0.12f, 0f);
        parilti.type = LightType.Point; parilti.range = 0.8f; parilti.intensity = 0.35f;
        parilti.color = new Color(0.6f, 0.62f, 0.85f); parilti.shadows = LightShadows.None;
        var iz = kokT.AddComponent<SisterTrace>();
        var si = new SerializedObject(iz);
        si.FindProperty("traceId").intValue = 4;
        si.FindProperty("revealLight").objectReferenceValue = parilti;
        si.ApplyModifiedPropertiesWithoutUndo();
        // ekran ışığı PencereGecis inişinde sönmesin
        var pg = kok.GetComponent<PencereGecis>();
        if (pg != null)
        {
            var sp = new SerializedObject(pg); var kp = sp.FindProperty("keepLights");
            kp.arraySize = kp.arraySize + 1; kp.GetArrayElementAtIndex(kp.arraySize - 1).objectReferenceValue = parilti;
            sp.ApplyModifiedPropertiesWithoutUndo();
        }
    }

    /// <summary>Kardeş izi 3: hafıza mutfağında Zeynep'in sandalyesinin dibinde ayının kopan gözü (siyah düğme + iplik).</summary>
    static void KurIzDugme(GameObject kok)
    {
        var eski = kok.transform.Find("Iz_Dugme");
        if (eski != null) Object.DestroyImmediate(eski.gameObject);
        const string Mat = "Assets/_Project/Materials/HafizaMarket/";
        var dm = AssetDatabase.LoadAssetAtPath<Material>(Mat + "HM_Iz_Dugme.mat");
        if (dm == null) { dm = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(dm, Mat + "HM_Iz_Dugme.mat"); }
        dm.SetColor("_BaseColor", new Color(0.02f, 0.02f, 0.025f)); dm.SetFloat("_Smoothness", 0.85f);
        EditorUtility.SetDirty(dm);
        var im = AssetDatabase.LoadAssetAtPath<Material>(Mat + "HM_Iz_Iplik.mat");
        if (im == null) { im = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(im, Mat + "HM_Iz_Iplik.mat"); }
        im.SetColor("_BaseColor", new Color(0.36f, 0.24f, 0.14f)); im.SetFloat("_Smoothness", 0.1f);
        EditorUtility.SetDirty(im);

        var kokD = new GameObject("Iz_Dugme");
        kokD.transform.SetParent(kok.transform, false);
        kokD.transform.SetPositionAndRotation(new Vector3(25.72f, 0f, 5.86f), Quaternion.Euler(0f, 35f, 0f));
        var bc = kokD.AddComponent<BoxCollider>();
        bc.center = new Vector3(0.01f, 0.012f, 0f); bc.size = new Vector3(0.08f, 0.03f, 0.06f);
        var dugme = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
        dugme.name = "Goz";
        Object.DestroyImmediate(dugme.GetComponent<Collider>());
        dugme.transform.SetParent(kokD.transform, false);
        dugme.transform.localPosition = new Vector3(0f, 0.004f, 0f);
        dugme.transform.localScale = new Vector3(0.04f, 0.005f, 0.04f);
        dugme.GetComponent<MeshRenderer>().sharedMaterial = dm;
        foreach (var (pos, rot, boy) in new[] { (new Vector3(0.022f, 0.0015f, 0.004f), 70f, 0.03f), (new Vector3(0.045f, 0.0015f, -0.006f), 120f, 0.025f) })
        {
            var ip = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            ip.name = "Iplik";
            Object.DestroyImmediate(ip.GetComponent<Collider>());
            ip.transform.SetParent(kokD.transform, false);
            ip.transform.localPosition = pos;
            ip.transform.localRotation = Quaternion.Euler(0f, rot, 90f);
            ip.transform.localScale = new Vector3(0.0018f, boy * 0.5f, 0.0018f);
            ip.GetComponent<MeshRenderer>().sharedMaterial = im;
        }
        var iz = kokD.AddComponent<SisterTrace>();
        var si = new SerializedObject(iz);
        si.FindProperty("traceId").intValue = 3;
        si.FindProperty("reach").floatValue = 2.2f;
        si.ApplyModifiedPropertiesWithoutUndo();
    }

    /// <summary>Kardeş izi 2: sınıfta ön sıranın üstünde Zeynep'in okul izin kâğıdı (veli: abisi).</summary>
    static void KurIzOkulKagidi(GameObject kok)
    {
        var eski = kok.transform.Find("Iz_OkulKagidi");
        if (eski != null) Object.DestroyImmediate(eski.gameObject);
        const string TexYol = "Assets/_Project/Textures/HafizaMarket/HM_Iz_OkulKagidi.png";
        var ti = (TextureImporter)AssetImporter.GetAtPath(TexYol);
        ti.textureCompression = TextureImporterCompression.Uncompressed; ti.filterMode = FilterMode.Trilinear; ti.anisoLevel = 8; ti.mipMapBias = -1f;
        ti.SaveAndReimport();
        const string MatYol = "Assets/_Project/Materials/HafizaMarket/HM_Iz_OkulKagidi.mat";
        var m = AssetDatabase.LoadAssetAtPath<Material>(MatYol);
        if (m == null) { m = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(m, MatYol); }
        m.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>(TexYol)); m.SetFloat("_Smoothness", 0.08f);
        EditorUtility.SetDirty(m);
        var kokK = new GameObject("Iz_OkulKagidi");
        kokK.transform.SetParent(kok.transform, false);
        kokK.transform.SetPositionAndRotation(new Vector3(30.04f, 0.751f, 3.62f), Quaternion.Euler(0f, 80f, 0f));
        var bc = kokK.AddComponent<BoxCollider>();
        bc.center = new Vector3(0f, 0.01f, 0f); bc.size = new Vector3(0.17f, 0.02f, 0.23f);
        var q = GameObject.CreatePrimitive(PrimitiveType.Quad);
        q.name = "Kagit";
        Object.DestroyImmediate(q.GetComponent<Collider>());
        q.transform.SetParent(kokK.transform, false);
        q.transform.localPosition = new Vector3(0f, 0.001f, 0f);
        q.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
        q.transform.localScale = new Vector3(0.15f, 0.21f, 1f);
        var r = q.GetComponent<MeshRenderer>();
        r.sharedMaterial = m; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        var iz = kokK.AddComponent<SisterTrace>();
        var si = new SerializedObject(iz);
        si.FindProperty("traceId").intValue = 2;
        si.ApplyModifiedPropertiesWithoutUndo();
    }

    /// <summary>Kardeş izi 1: depo duvarında prize takılı yıldız gece lambası (aydınlıkta fark edilmez).</summary>
    static void KurIzYildiz(GameObject kok)
    {
        var eski = kok.transform.Find("Iz_YildizLamba");
        if (eski != null) Object.DestroyImmediate(eski.gameObject);
        const string Mat = "Assets/_Project/Materials/HafizaMarket/";
        const string TexYol = "Assets/_Project/Textures/HafizaMarket/HM_Iz_YildizLamba.png";
        var ti = (TextureImporter)AssetImporter.GetAtPath(TexYol);
        ti.alphaIsTransparency = true; ti.SaveAndReimport();
        var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(TexYol);
        var ym = AssetDatabase.LoadAssetAtPath<Material>(Mat + "HM_Iz_Yildiz.mat");
        if (ym == null) { ym = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(ym, Mat + "HM_Iz_Yildiz.mat"); }
        ym.SetTexture("_BaseMap", tex);
        ym.SetFloat("_AlphaClip", 1f); ym.SetFloat("_Cutoff", 0.5f); ym.EnableKeyword("_ALPHATEST_ON"); ym.renderQueue = 2450;
        ym.EnableKeyword("_EMISSION"); ym.SetTexture("_EmissionMap", tex); ym.SetColor("_EmissionColor", new Color(1f, 0.8f, 0.45f) * 0.45f); ym.SetColor("_BaseColor", new Color(0.8f, 0.8f, 0.8f));
        ym.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None;
        EditorUtility.SetDirty(ym);
        var pm = AssetDatabase.LoadAssetAtPath<Material>(Mat + "HM_Iz_Priz.mat");
        if (pm == null) { pm = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(pm, Mat + "HM_Iz_Priz.mat"); }
        pm.SetColor("_BaseColor", new Color(0.86f, 0.85f, 0.8f)); pm.SetFloat("_Smoothness", 0.4f);
        EditorUtility.SetDirty(pm);

        var kokY = new GameObject("Iz_YildizLamba");
        kokY.transform.SetParent(kok.transform, false);
        kokY.transform.SetPositionAndRotation(new Vector3(7.8f, 0.32f, 0.755f), Quaternion.identity);
        var bc = kokY.AddComponent<BoxCollider>();
        bc.center = new Vector3(0f, 0f, 0.03f); bc.size = new Vector3(0.13f, 0.14f, 0.06f);
        var priz = GameObject.CreatePrimitive(PrimitiveType.Cube);
        priz.name = "Priz";
        Object.DestroyImmediate(priz.GetComponent<Collider>());
        priz.transform.SetParent(kokY.transform, false);
        priz.transform.localPosition = new Vector3(0f, 0f, 0.008f);
        priz.transform.localScale = new Vector3(0.08f, 0.08f, 0.016f);
        priz.GetComponent<MeshRenderer>().sharedMaterial = pm;
        var yildiz = GameObject.CreatePrimitive(PrimitiveType.Quad);
        yildiz.name = "Yildiz";
        Object.DestroyImmediate(yildiz.GetComponent<Collider>());
        yildiz.transform.SetParent(kokY.transform, false);
        yildiz.transform.localPosition = new Vector3(0f, 0f, 0.03f);
        yildiz.transform.localRotation = Quaternion.Euler(0f, 180f, 0f);   // koridora (+z) bakar
        yildiz.transform.localScale = new Vector3(0.11f, 0.11f, 1f);
        var yr = yildiz.GetComponent<MeshRenderer>();
        yr.sharedMaterial = ym; yr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        var isik = new GameObject("YildizIsigi").AddComponent<Light>();
        isik.transform.SetParent(kokY.transform, false);
        isik.transform.localPosition = new Vector3(0f, 0.05f, 0.3f);
        isik.type = LightType.Point; isik.range = 1.2f; isik.intensity = 0.3f;
        isik.color = new Color(1f, 0.78f, 0.42f); isik.shadows = LightShadows.None;
        var iz = kokY.AddComponent<SisterTrace>();
        var si = new SerializedObject(iz);
        si.FindProperty("traceId").intValue = 1;
        si.FindProperty("reach").floatValue = 2.0f;
        si.FindProperty("revealLight").objectReferenceValue = isik;
        si.ApplyModifiedPropertiesWithoutUndo();
    }

    /// <summary>Kardeş izi 0: kasa tezgâhının ucunda kraft kâğıda sarılı, kardeşe ayrılmış çikolata ("for Z").</summary>
    static void KurIzCikolata(GameObject kok)
    {
        var eski = kok.transform.Find("Iz_Cikolata");
        if (eski != null) Object.DestroyImmediate(eski.gameObject);
        const string Mat = "Assets/_Project/Materials/HafizaMarket/";
        var cm = AssetDatabase.LoadAssetAtPath<Material>(Mat + "HM_Iz_Cikolata.mat");
        if (cm == null) { cm = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(cm, Mat + "HM_Iz_Cikolata.mat"); }
        cm.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/_Project/Textures/HafizaMarket/HM_Iz_Cikolata.png"));
        cm.SetFloat("_Smoothness", 0.12f);
        EditorUtility.SetDirty(cm);
        var kokC = new GameObject("Iz_Cikolata");
        kokC.transform.SetParent(kok.transform, false);
        kokC.transform.SetPositionAndRotation(new Vector3(5.0f, 0.97f, 0.66f), Quaternion.Euler(0f, 17f, 0f));
        var bc = kokC.AddComponent<BoxCollider>();
        bc.center = new Vector3(0f, 0.012f, 0f); bc.size = new Vector3(0.14f, 0.03f, 0.08f);
        var paket = GameObject.CreatePrimitive(PrimitiveType.Cube);
        paket.name = "Paket";
        Object.DestroyImmediate(paket.GetComponent<Collider>());
        paket.transform.SetParent(kokC.transform, false);
        paket.transform.localPosition = new Vector3(0f, 0.009f, 0f);
        paket.transform.localScale = new Vector3(0.11f, 0.018f, 0.055f);
        paket.GetComponent<MeshRenderer>().sharedMaterial = cm;
        var iz = kokC.AddComponent<SisterTrace>();
        var si = new SerializedObject(iz);
        si.FindProperty("traceId").intValue = 0;
        si.ApplyModifiedPropertiesWithoutUndo();
    }
}
