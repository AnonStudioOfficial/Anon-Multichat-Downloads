import io, json, os, pathlib, tempfile, textwrap, unittest
from unittest.mock import patch
WORKFLOW = pathlib.Path(__file__).parents[1] / '.github' / 'workflows' / 'avisos-multichat.yml'
CODE = textwrap.dedent(WORKFLOW.read_text(encoding='utf-8-sig').split('        run: |\n', 1)[1])
FAKE_HOOK = 'https://discord.com/api/webhooks/123456789012345/fake-token-for-tests'
CHANNEL = '123456789012345678'
class Response(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *args): self.close()
class NotificationTests(unittest.TestCase):
    def simulate(self, actual=CHANNEL, channel=CHANNEL, webhook=FAKE_HOOK, draft=False, wrong_release=False, network_error=False):
        calls = []
        release = {'draft':draft,'tag_name':'v6.2.0-beta.1','body':'## Novidades\n\n- Fontes personalizadas.\n- Modelos de alertas.\n\n## Atualização\n- Este item não é novidade.','html_url':'https://github.com/AnonStudioOfficial/' + ('Anon-Multistream' if wrong_release else 'Anon-Multichat-Downloads') + '/releases/tag/v6.2.0-beta.1'}
        with tempfile.TemporaryDirectory() as temp:
            event = pathlib.Path(temp)/'event.json'; event.write_text(json.dumps({'release':release}),encoding='utf-8')
            def urlopen(request, timeout):
                if network_error: raise ValueError('sensitive raw URL must never appear')
                calls.append(request)
                return Response(json.dumps({'channel_id':actual} if request.data is None else {}).encode())
            env={'DISCORD_WEBHOOK':webhook,'EXPECTED_CHANNEL_ID':channel,'GITHUB_EVENT_PATH':str(event)}
            with patch.dict(os.environ, env), patch('urllib.request.urlopen', urlopen):
                try: exec(compile(CODE,str(WORKFLOW),'exec'),{})
                except SystemExit as error: return calls,str(error)
            return calls,None
    def test_channel_guard(self):
        calls,error=self.simulate(actual='999999999999999999'); self.assertIn('bloqueado',error); self.assertFalse(any(c.data for c in calls))
    def test_missing_secret(self):
        calls,error=self.simulate(webhook=''); self.assertEqual(calls,[]); self.assertIn('secret',error)
    def test_missing_channel(self):
        calls,error=self.simulate(channel=''); self.assertEqual(calls,[]); self.assertIn('variável',error)
    def test_other_product_and_draft(self):
        for args in ({'wrong_release':True},{'draft':True}):
            calls,error=self.simulate(**args); self.assertTrue(error); self.assertFalse(any(c.data for c in calls))
    def test_multichat_only_and_no_mentions(self):
        calls,error=self.simulate(); self.assertIsNone(error); posted=[c for c in calls if c.data]; self.assertEqual(len(posted),1); body=json.loads(posted[0].data); self.assertEqual(body['allowed_mentions'],{'parse':[]}); self.assertIn('Anon-Multichat-Downloads',body['content']); self.assertNotIn(FAKE_HOOK,posted[0].data.decode())
        self.assertNotIn('embeds',body); self.assertEqual(body['flags'],4)
        self.assertIn('**Anon Multichat 6.2.0-beta.1 disponível!**',body['content'])
        self.assertIn('• Fontes personalizadas.\n• Modelos de alertas.',body['content'])
        self.assertNotIn('Este item não é novidade.',body['content'])
        self.assertIn('**Como atualizar:**',body['content']); self.assertLessEqual(len(body['content']),2000)
    def test_network_error_redacted(self):
        _,error=self.simulate(network_error=True); self.assertNotIn('sensitive raw URL',error); self.assertIn('omitidos',error)
if __name__=='__main__': unittest.main()
