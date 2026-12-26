// Lights the maps of `pxw.py normals` in Unity's 2D renderer and writes a picture of every case to <project>/shots.
//
// 1. An empty project folder; Packages/manifest.json with com.unity.render-pipelines.universal, com.unity.2d.sprite and
//    com.unity.modules.imageconversion in the versions of the editor. This file goes to Assets/Editor/Shots.cs. Make the folder shots.
// 2. Assets/Art: guard.png (the figure of 2026-12-25-wiki-verify-materials.py) with guard_n.png and guard_m.png, dome.png (a grey disc of
//    44 px on 48 x 48) with dome_n.png, and the same as domed.png with a map made with --green-down as domed_n.png.
// 3. Unity -batchmode -projectPath <project> -executeMethod Shots.Run -logFile <log>. No -nographics and no -quit.
// A lamp updates itself only in LateUpdate, which never runs in batch mode, so it is called here.
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
public static class Shots {
  static Camera cam;
  static void Import(string n, bool normal, params (string, string)[] extra) {
    var p = "Assets/Art/" + n + ".png"; AssetDatabase.ImportAsset(p); var t = (TextureImporter)AssetImporter.GetAtPath(p);
    t.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Sprite; t.filterMode = FilterMode.Point; t.textureCompression = TextureImporterCompression.Uncompressed; t.mipmapEnabled = false; t.npotScale = TextureImporterNPOTScale.None;
    if (!normal) { t.spriteImportMode = SpriteImportMode.Single; t.spritePixelsPerUnit = 16; }
    if (n.EndsWith("_m")) t.sRGBTexture = false;
    if (extra.Length > 0) t.secondarySpriteTextures = extra.Select(e => new SecondarySpriteTexture { name = e.Item1, texture = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Art/" + e.Item2 + ".png") }).ToArray();
    t.SaveAndReimport();
  }
  static Light2D Lamp(Light2D.LightType type, Vector2 at, float power, int style) {
    var l = new GameObject("l").AddComponent<Light2D>(); l.lightType = type; l.transform.position = at; l.intensity = power; l.blendStyleIndex = style; l.color = Color.white;
    var s = new SerializedObject(l);
    if (type == Light2D.LightType.Point) { s.FindProperty("m_PointLightOuterRadius").floatValue = 14; s.FindProperty("m_PointLightInnerRadius").floatValue = 1; s.FindProperty("m_NormalMapQuality").intValue = 1; s.FindProperty("m_NormalMapDistance").floatValue = 2; }
    s.ApplyModifiedPropertiesWithoutUndo(); foreach (var n in new[] { "UpdateMesh", "LateUpdate" }) typeof(Light2D).GetMethods(System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Public).FirstOrDefault(m => m.Name == n && m.GetParameters().Length == 0)?.Invoke(l, null); return l;
  }
  static void Shot(string file) {
    var rt = new RenderTexture(192, 208, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); cam.targetTexture = rt;
    for (int i = 0; i < 2; i++) { var rq = new UniversalRenderPipeline.SingleCameraRequest { destination = rt }; if (RenderPipeline.SupportsRenderRequest(cam, rq)) RenderPipeline.SubmitRenderRequest(cam, rq); else cam.Render(); }
    RenderTexture.active = rt; var t = new Texture2D(192, 208, TextureFormat.RGBA32, false); t.ReadPixels(new Rect(0, 0, 192, 208), 0, 0); t.Apply(); File.WriteAllBytes("shots/" + file + ".png", t.EncodeToPNG());
  }
  static void Scene(string sprite) {
    EditorSceneManager.NewScene(NewSceneSetup.EmptyScene); cam = new GameObject("c").AddComponent<Camera>(); cam.orthographic = true; cam.orthographicSize = 208f / 4 / 16 / 2; cam.transform.position = new Vector3(0, 0, -10); cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = Color.black;
    var r = new GameObject("s").AddComponent<SpriteRenderer>(); r.sprite = AssetDatabase.LoadAssetAtPath<Sprite>("Assets/Art/" + sprite + ".png"); r.sharedMaterial = new Material(Shader.Find("Universal Render Pipeline/2D/Sprite-Lit-Default"));
  }
  public static void Run() {
    ShaderUtil.allowAsyncCompilation = false;
    Import("guard_n", true); Import("guard_m", false); Import("dome_n", true); Import("domed_n", true);
    Import("guard", false, ("_NormalMap", "guard_n"), ("_MaskTex", "guard_m")); Import("dome", false, ("_NormalMap", "dome_n")); Import("domed", false, ("_NormalMap", "domed_n"));
    var data = ScriptableObject.CreateInstance<Renderer2DData>(); AssetDatabase.CreateAsset(data, "Assets/r.asset"); ResourceReloader.ReloadAllNullIn(data, "Packages/com.unity.render-pipelines.universal");
    var urp = UniversalRenderPipelineAsset.Create(data); AssetDatabase.CreateAsset(urp, "Assets/u.asset"); GraphicsSettings.defaultRenderPipeline = urp; QualitySettings.renderPipeline = urp;
    var so = new SerializedObject(data).FindProperty("m_LightBlendStyles"); for (int i = 0; i < so.arraySize; i++) { var e = so.GetArrayElementAtIndex(i); Debug.Log("SHOTS style " + i + " " + e.FindPropertyRelative("name").stringValue + " mask " + e.FindPropertyRelative("maskTextureChannel").intValue + " mode " + e.FindPropertyRelative("blendMode").intValue); }
    Debug.Log("SHOTS colour space " + PlayerSettings.colorSpace);
    foreach (var d in new[] { "dome", "domed" }) foreach (var (n, at) in new[] { ("left", Vector2.left), ("right", Vector2.right), ("up", Vector2.up), ("down", Vector2.down) }) { Scene(d); Lamp(Light2D.LightType.Global, Vector2.zero, 0.05f, 0); Lamp(Light2D.LightType.Point, at * 4, 1, 0); Shot(d + "_" + n); }
    Scene("guard"); Lamp(Light2D.LightType.Global, Vector2.zero, 0.15f, 0); Shot("guard_dark"); Lamp(Light2D.LightType.Global, Vector2.zero, 1, 3); Shot("guard_glow");
    Scene("guard"); Lamp(Light2D.LightType.Global, Vector2.zero, 0.15f, 0); Lamp(Light2D.LightType.Global, Vector2.zero, 1, 2); Shot("guard_mulmask");
    Scene("guard"); Lamp(Light2D.LightType.Global, Vector2.zero, 1, 0); Shot("guard_day");
    foreach (var (n, at) in new[] { ("left", Vector2.left), ("right", Vector2.right) }) { Scene("dome"); Object.FindAnyObjectByType<SpriteRenderer>().flipX = true; Lamp(Light2D.LightType.Global, Vector2.zero, 0.05f, 0); Lamp(Light2D.LightType.Point, at * 4, 1, 0); Shot("flip_" + n); }
    Debug.Log("SHOTS done"); EditorApplication.Exit(0);
  }
}
