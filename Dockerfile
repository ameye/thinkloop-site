FROM python:3.12-alpine AS stamp
WORKDIR /site
COPY index.html stamp_vitalis.py ./
# Fails the build if the live service cannot be read: a page that cannot be stamped must not ship.
RUN python stamp_vitalis.py index.html

FROM nginx:alpine
COPY --from=stamp /site/index.html /usr/share/nginx/html/index.html
COPY logo.svg /usr/share/nginx/html/logo.svg
COPY logo-lockup.svg /usr/share/nginx/html/logo-lockup.svg
COPY logo.png /usr/share/nginx/html/logo.png
COPY logo-lockup.png /usr/share/nginx/html/logo-lockup.png
COPY founder-headshot.jpg /usr/share/nginx/html/founder-headshot.jpg
COPY robots.txt /usr/share/nginx/html/robots.txt
COPY sitemap.xml /usr/share/nginx/html/sitemap.xml
COPY fonts /usr/share/nginx/html/fonts
COPY resources /usr/share/nginx/html/resources
COPY projects /usr/share/nginx/html/projects
COPY blog /usr/share/nginx/html/blog
COPY 404.html /usr/share/nginx/html/404.html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
