"""Run a real SDK client against the server subprocess via MCP stdio."""
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0,str(HERE))
from mcp_api import bounded_file, compact, recipe_info, request_info, sprite_info

JOB = "coral-crab.geometry-validation.002"
JOB_V2 = "coral-crab.full-v2.001"
ASSET = "coral-crab"


class ApiTests(unittest.TestCase):
    def test_bounded_response(self):
        with self.assertRaisesRegex(ValueError,"budget"):
            compact({"data":"x"*5000})

    def test_recipe_and_request(self):
        self.assertEqual(recipe_info(ASSET)["status"],"ok")
        self.assertEqual(request_info(JOB)["plan"]["asset"],ASSET)
        for value in ("../secret","/etc/passwd","bad/id"):
            with self.subTest(value=value),self.assertRaises(ValueError):
                recipe_info(value)

    def test_scope_and_size(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root/"small").write_bytes(b"1234")
            self.assertEqual(bounded_file(root,"small",4),root/"small")
            with self.assertRaises(ValueError):
                bounded_file(root,"small",3)
            with self.assertRaises(ValueError):
                bounded_file(root,"../secret",4)
            (root/"alias").symlink_to(root/"small")
            with self.assertRaises(ValueError):
                bounded_file(root,"alias",4)

    def test_unknown_request(self):
        with self.assertRaises(ValueError):
            request_info("does-not-exist")

    def test_v2_request_contract(self):
        result = request_info(JOB_V2)
        self.assertEqual(result["contract"],"CH_TERRANIA_BAKE_REQUEST_V2")
        self.assertEqual(result["plan"]["layout_version"],2)
        self.assertEqual(result["plan"]["frame_count"],32)
        self.assertEqual(request_info(JOB)["contract"],"CH_TERRANIA_BAKE_REQUEST_V1")

    def test_bad_sha(self):
        with self.assertRaises(ValueError):
            sprite_info(JOB,"not-a-hash")


class WireTests(unittest.IsolatedAsyncioTestCase):
    async def test_stdio_discovery_and_calls(self):
        # Synthetic PNG, never presented as rendered art. Temporary staging only.
        directory = ROOT/"out/ch_blender_mcp"/JOB
        directory.mkdir(parents=True,exist_ok=False)
        self.addCleanup(shutil.rmtree,directory)
        c = recipe_info(ASSET)["registry"]["cell"]
        img = Image.new("RGBA",(8*c,3*c))
        for row in range(3):
            for col in range(8):
                x,y = col*c,row*c
                img.paste((60,90,120,255),(x+10,y+10,x+c-10,y+c-10))
        png=directory/(ASSET+".png")
        img.save(png)
        raw=png.read_bytes()
        digest=hashlib.sha256(raw).hexdigest()
        directory_v2 = ROOT/"out/ch_blender_mcp"/JOB_V2
        directory_v2.mkdir(parents=True,exist_ok=False)
        self.addCleanup(shutil.rmtree,directory_v2)
        png_v2 = directory_v2/(ASSET+".png")
        # Deliberately stage a V1 image under the V2 request first.
        png_v2.write_bytes(raw)
        img_v2 = Image.new("RGBA",(8*c,4*c))
        img_v2.paste(img,(0,0))
        for col in range(8):
            x = col*c
            img_v2.paste((70,90,120,255),(x+10,3*c+10,x+c-10,4*c-10))
        params=StdioServerParameters(command=sys.executable,args=[str(HERE/"server.py")],cwd=str(ROOT))
        async with stdio_client(params) as (read,write):
            async with ClientSession(read,write) as session:
                await session.initialize()
                tools=(await session.list_tools()).tools
                expected={"ch_capabilities","ch_list_materials","ch_describe_material","ch_linearize_color",
                          "ch_validate_recipe","ch_validate_bake_request","ch_audit_sprite"}
                self.assertEqual({t.name for t in tools},expected)
                self.assertTrue(all(t.annotations.readOnlyHint and not t.annotations.destructiveHint for t in tools))

                async def call(name,args):
                    result=await session.call_tool(name,args)
                    self.assertFalse(result.isError,str(result.content))
                    self.assertEqual(len(result.content),1)
                    self.assertLessEqual(len(result.content[0].text.encode()),4096)
                    return json.loads(result.content[0].text)

                self.assertEqual(len((await call("ch_capabilities",{}))["profiles"]),3)
                self.assertEqual((await call("ch_capabilities",{"profile":"terrania"}))["profile"]["blender"],"5.3.0")
                self.assertEqual(len((await call("ch_list_materials",{}))["materials"]),18)
                self.assertEqual((await call("ch_describe_material",{"material_id":"coral-crab.shell"}))["material"]["id"],"coral-crab.shell")
                self.assertAlmostEqual((await call("ch_linearize_color",{"hex_srgb":"#808080"}))["sceneLinearRGB"][0],.2158605,places=6)
                self.assertEqual((await call("ch_validate_recipe",{"asset_id":ASSET}))["status"],"ok")
                self.assertEqual((await call("ch_validate_bake_request",{"job_id":JOB}))["plan"]["asset"],ASSET)
                audit=await call("ch_audit_sprite",{"job_id":JOB,"expected_sha256":digest})
                self.assertEqual(audit["promotion"],"candidate-not-approved")
                self.assertEqual(audit["sha256"],digest)
                self.assertEqual((audit["layoutVersion"],audit["poses"],audit["maxBytes"]),(1,24,250000))
                plan_v2 = await call("ch_validate_bake_request",{"job_id":JOB_V2})
                self.assertEqual(plan_v2["contract"],"CH_TERRANIA_BAKE_REQUEST_V2")
                wrong = await session.call_tool("ch_audit_sprite",{"job_id":JOB_V2,"expected_sha256":digest})
                self.assertTrue(wrong.isError)
                self.assertIn("4 rows",wrong.content[0].text)
                img_v2.save(png_v2)
                raw_v2 = png_v2.read_bytes()
                digest_v2 = hashlib.sha256(raw_v2).hexdigest()
                audit_v2 = await call("ch_audit_sprite",{"job_id":JOB_V2,"expected_sha256":digest_v2})
                self.assertEqual((audit_v2["layoutVersion"],audit_v2["poses"],audit_v2["maxBytes"]),(2,32,350000))
                self.assertEqual(audit_v2["budgetStatus"],"provisional")
                self.assertEqual(set(audit_v2["idle"]),{"front","back","side","west"})
                self.assertEqual(audit_v2["sha256"],digest_v2)
                self.assertEqual(audit_v2["promotion"],"candidate-not-approved")
                self.assertEqual(png_v2.read_bytes(),raw_v2)
                for name,args in [("ch_validate_recipe",{"asset_id":"../secret"}),
                                  ("ch_audit_sprite",{"job_id":JOB,"expected_sha256":"a"*64}),
                                  ("ch_describe_material",{"material_id":"../secret"}),
                                  ("ch_capabilities",{"profile":"unknown"})]:
                    error=await session.call_tool(name,args)
                    self.assertTrue(error.isError)
                    self.assertIn("CH_MCP_INPUT_INVALID",error.content[0].text)
        self.assertEqual(png.read_bytes(),raw)
        self.assertEqual(list(directory.iterdir()),[png])


if __name__=="__main__":
    unittest.main()
