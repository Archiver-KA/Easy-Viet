import sys
exec(open('test.py').read().split("snap('home')")[0].replace("http://127.0.0.1:8367/Buddy7.html",sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8367/Buddy7.html"))
ev('panel("edit")')
t.set_input_files('#file','out/custom.json');t.wait_for_timeout(650)
print(ev("[custom,room.items.length,catalog.user_CubeTest?.size,$('toast').textContent]"),flush=True)
assert ev('room.items.length===46&&!!catalog.user_CubeTest')
ev('commit(home);panel("live");select("cold");speed=2;')
t.wait_for_function("mode==='do'",timeout=10000);t.click('#edit')
t.wait_for_function('editing',timeout=12000);print(ev('[mode,editing]'))
t.click('#live');t.click('#closet')
for i in range(6):
 for j in [0,2,1]:
  t.locator('#picks .row').nth(i).locator('button').nth(j).click()
  assert ev('Object.values(style)')[i]==j
print('passed')
b.close()
