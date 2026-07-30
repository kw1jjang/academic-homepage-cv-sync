# Optional: local site preview without installing Ruby on your machine.
# GitHub Pages does not use this file — it builds the site server-side.
#
#   docker compose up        # then open http://localhost:4000
FROM ruby:3.2

ENV LC_ALL C.UTF-8
ENV LANG en_US.UTF-8
ENV LANGUAGE en_US.UTF-8

WORKDIR /usr/src/app

COPY Gemfile ./
RUN bundle install

EXPOSE 4000
