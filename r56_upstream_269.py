#!/usr/bin/env python3
"""KoTo Lite r56: the same app on the upstream Kototoro 2.6.9 base.

manga_build.sh now checks out v2.6.9 (was v2.6.7) before the patch, the
manga-only merge and the r6-r55 chain. This step only records the base move
and bumps versionCode 1341 (r55) -> 1342, asserting the base really is 2.6.9
and the database version is unchanged, so his library carries over.
"""
import sys

GRADLE = 'app/build.gradle'
DB = 'core-db/src/commonMain/kotlin/org/skepsun/kototoro/core/db/MangaDatabase.kt'


def die(message):
    print('r56: ' + message)
    sys.exit(1)


def read(path):
    with open(path, encoding='utf-8') as handle:
        return handle.read()


gradle = read(GRADLE)
if "versionName = '2.6.9'" not in gradle:
    die('base is not upstream 2.6.9')
if 'DATABASE_VERSION = 93' not in read(DB):
    die('database version changed upstream; check migration before shipping')
if gradle.count('\t\tversionCode = 1341') != 1:
    die('expected versionCode 1341 from r55')
gradle = gradle.replace('\t\tversionCode = 1341', '\t\tversionCode = 1342')

# The manga-only merge (-X theirs) takes the fork's older head of
# app/build.gradle, which predates upstream's LAN-sync defs, while the
# upstream body below still references them (sourceSets, buildConfigField).
# Restore the defs, off: KoTo-Lite ships without LAN sync, so the
# noLanCamera source set is used everywhere.
LAN_DEFS = (
    "def lanPairingExperimental = false\n"
    "def lanSyncRelease = false\n"
    "def lanPairingNativeArtifact = null\n"
)
if 'def lanPairingExperimental' not in gradle:
    anchor = "def arm64OnlyBuild = gradle.startParameter.projectProperties.containsKey('mangaOnlyArm64')\n"
    if gradle.count(anchor) != 1:
        die('arm64OnlyBuild anchor not found for LAN defs')
    gradle = gradle.replace(anchor, anchor + LAN_DEFS)
for name in ('lanPairingExperimental', 'lanSyncRelease', 'lanPairingNativeArtifact'):
    if ('def ' + name) not in gradle:
        die('missing gradle def ' + name)

with open(GRADLE, 'w', encoding='utf-8') as handle:
    handle.write(gradle)

print('r56: rebuilt on upstream 2.6.9, versionCode 1342')
