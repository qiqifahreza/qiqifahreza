[Inter Variable v4.1](https://github.com/rsms/inter/blob/v4.1/docs/font-files/InterVariable.woff2) · [SIL Open Font License](OFL.txt)

The local WOFF2 is a Latin subset retaining the weight and optical size axes.
To rebuild from the upstream WOFF2 using FontTools and Brotli, run

```sh
pyftsubset InterVariable.woff2 --output-file=.github/fonts/InterVariable.woff2 --flavor=woff2 --unicodes=U+0020-007E,U+00A0-00FF,U+2010-2027,U+2192 --layout-features='kern,liga,tnum,case' --name-IDs='*'
```
