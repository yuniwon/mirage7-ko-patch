using System;
using BepInEx;
using HarmonyLib;

namespace Mirage7KoreanPatch
{
    [BepInPlugin("mirage7.ko.addressablescrcbypass", "Mirage 7 Korean Addressables CRC Bypass", "0.1.0")]
    public sealed class Mirage7AddressablesCrcBypass : BaseUnityPlugin
    {
        private void Awake()
        {
            try
            {
                var harmony = new Harmony("mirage7.ko.addressablescrcbypass");
                var optionsType = AccessTools.TypeByName("UnityEngine.ResourceManagement.ResourceProviders.AssetBundleRequestOptions");
                if (optionsType == null)
                {
                    Logger.LogWarning("AssetBundleRequestOptions type was not found.");
                    return;
                }

                var crcGetter = AccessTools.PropertyGetter(optionsType, "Crc");
                if (crcGetter != null)
                {
                    harmony.Patch(crcGetter, postfix: new HarmonyMethod(typeof(Mirage7AddressablesCrcBypass), nameof(CrcPostfix)));
                    Logger.LogInfo("Patched AssetBundleRequestOptions.Crc getter.");
                }
                else
                {
                    Logger.LogWarning("AssetBundleRequestOptions.Crc getter was not found.");
                }

                var useCrcGetter = AccessTools.PropertyGetter(optionsType, "UseCrcForCachedBundle");
                if (useCrcGetter != null)
                {
                    harmony.Patch(useCrcGetter, postfix: new HarmonyMethod(typeof(Mirage7AddressablesCrcBypass), nameof(UseCrcPostfix)));
                    Logger.LogInfo("Patched AssetBundleRequestOptions.UseCrcForCachedBundle getter.");
                }
            }
            catch (Exception ex)
            {
                Logger.LogError(ex);
            }
        }

        private static void CrcPostfix(ref uint __result)
        {
            __result = 0;
        }

        private static void UseCrcPostfix(ref bool __result)
        {
            __result = false;
        }
    }
}
