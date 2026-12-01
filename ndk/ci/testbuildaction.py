# Copyright (C) 2025 The Android Open Source Project
# SPDX-License-Identifier: Apache-2.0
import asyncio
from pathlib import Path

from ndk.buildtests import App
from ndk.paths import get_dist_dir, get_out_dir

from .action import Action


class TestBuildAction(Action):
    """Action for building the tests with a prebuilt NDK."""

    def __init__(self, build_id: str, dist_dir: Path) -> None:
        self.build_id = build_id
        self.dist_dir = dist_dir

    # In postsubmit, win64 and win64_tests share a build ID, but ABTD assigns
    # them different build IDs. Fall back to the single cached NDK zip.
    def _find_ndk_zip(self) -> Path:
        artifacts_dir = Path("out/prebuilt_cached/artifacts/ndk")
        exact = artifacts_dir / f"android-ndk-{self.build_id}-windows-x86_64.zip"
        if exact.exists():
            return exact

        matches = sorted(artifacts_dir.glob("android-ndk-*-windows-x86_64.zip"))
        if len(matches) == 1:
            return matches[0]
        if len(matches) > 1:
            raise RuntimeError(
                f"Expected one NDK zip in {artifacts_dir}, found: "
                + ", ".join(str(m) for m in matches)
            )
        raise FileNotFoundError(
            f"No android-ndk-*-windows-x86_64.zip found in {artifacts_dir}"
        )

    def run(self) -> None:
        asyncio.run(
            App(
                ndk_path=self._find_ndk_zip(),
                out_dir=get_out_dir(),
                dist_dir=get_dist_dir(),
                clean=False,
                package=True,
            ).run()
        )
