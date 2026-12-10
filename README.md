# env-sample

`.env` 不能提交，可同事又需要知道有哪些键。这个脚本生成一份示例：键留下，值换成占位。

```powershell
python env_sample.py .env
python env_sample.py .env -o .env.example
```

密码、token、secret、key 会写成「换成你自己的，不要提交真值」。地址写成 `https://example.com`，端口写成 `5432`。注释原样保留。

写完会再查一遍：原来那些长度超过 5 的值，只要还出现在示例里，就停下来，不写文件。

不覆盖你的 `.env`。不联网。

## 许可

MIT
